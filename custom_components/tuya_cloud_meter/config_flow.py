"""Config flow for Tuya Cloud Meter."""

from __future__ import annotations

import asyncio
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult, OptionsFlowWithReload
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import TuyaCloudAuthError, TuyaCloudClient, TuyaCloudError
from .const import (
    CONF_CLIENT_ID,
    CONF_CLIENT_SECRET,
    CONF_DEVICE_ID,
    CONF_ENABLE_LOCAL_REFRESH,
    CONF_ENDPOINT,
    CONF_LOCAL_HOST,
    CONF_LOCAL_KEY,
    CONF_REFRESH_INTERVAL,
    CONF_SCAN_INTERVAL,
    DEFAULT_ENDPOINT,
    DEFAULT_REFRESH_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    ENDPOINTS,
    MAX_REFRESH_INTERVAL,
    MAX_SCAN_INTERVAL,
    MIN_REFRESH_INTERVAL,
    MIN_SCAN_INTERVAL,
)
from .decoder import InvalidMeterData, decode_status
from .local_refresh import TuyaLocalRefresher, TuyaLocalRefreshError


def _scan_interval_selector(default: int):
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=MIN_SCAN_INTERVAL,
            max=MAX_SCAN_INTERVAL,
            step=5,
            unit_of_measurement="s",
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _refresh_interval_selector():
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=MIN_REFRESH_INTERVAL,
            max=MAX_REFRESH_INTERVAL,
            step=5,
            unit_of_measurement="s",
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _local_config_complete(values: dict[str, Any]) -> bool:
    if not values.get(CONF_ENABLE_LOCAL_REFRESH, False):
        return True
    host = str(values.get(CONF_LOCAL_HOST, "")).strip()
    key = str(values.get(CONF_LOCAL_KEY, "")).strip()
    return bool(host) and bool(key)


class TuyaCloudMeterConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Tuya Cloud Meter."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle initial configuration."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if not _local_config_complete(user_input):
                errors["base"] = "local_config_incomplete"
            else:
                local_host = str(user_input.get(CONF_LOCAL_HOST, "")).strip()
                local_key = str(user_input.get(CONF_LOCAL_KEY, "")).strip()
                if user_input.get(CONF_ENABLE_LOCAL_REFRESH, False):
                    refresher = TuyaLocalRefresher(
                        self.hass,
                        user_input[CONF_DEVICE_ID],
                        local_host,
                        local_key,
                    )
                    try:
                        await refresher.async_refresh()
                        await asyncio.sleep(2)
                    except TuyaLocalRefreshError:
                        errors["base"] = "local_refresh_failed"

            if not errors:
                client = TuyaCloudClient(
                    async_get_clientsession(self.hass),
                    ENDPOINTS[user_input[CONF_ENDPOINT]][1],
                    user_input[CONF_CLIENT_ID],
                    user_input[CONF_CLIENT_SECRET],
                    user_input[CONF_DEVICE_ID],
                )
                try:
                    decode_status(await client.async_get_status())
                except TuyaCloudAuthError:
                    errors["base"] = "invalid_auth"
                except InvalidMeterData:
                    errors["base"] = "missing_realtime_data"
                except TuyaCloudError:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(user_input[CONF_DEVICE_ID])
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title="TY52-2068 Cloud Meter", data=user_input
                    )

        schema = vol.Schema(
            {
                vol.Required(CONF_CLIENT_ID): selector.TextSelector(),
                vol.Required(CONF_CLIENT_SECRET): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required(CONF_DEVICE_ID): selector.TextSelector(),
                vol.Required(CONF_ENDPOINT, default=DEFAULT_ENDPOINT): vol.In(
                    {key: label for key, (label, _) in ENDPOINTS.items()}
                ),
                vol.Required(
                    CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                ): _scan_interval_selector(DEFAULT_SCAN_INTERVAL),
                vol.Required(
                    CONF_ENABLE_LOCAL_REFRESH, default=False
                ): selector.BooleanSelector(),
                vol.Optional(CONF_LOCAL_HOST, default=""): selector.TextSelector(),
                vol.Optional(CONF_LOCAL_KEY, default=""): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required(
                    CONF_REFRESH_INTERVAL, default=DEFAULT_REFRESH_INTERVAL
                ): _refresh_interval_selector(),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the options flow."""
        return TuyaCloudMeterOptionsFlow()


class TuyaCloudMeterOptionsFlow(OptionsFlowWithReload):
    """Allow the polling interval to be changed."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage integration options."""
        if user_input is not None:
            user_input = {
                **user_input,
                CONF_DEVICE_ID: str(user_input.get(CONF_DEVICE_ID, "")).strip(),
                CONF_LOCAL_HOST: str(user_input.get(CONF_LOCAL_HOST, "")).strip(),
                CONF_LOCAL_KEY: str(user_input.get(CONF_LOCAL_KEY, "")).strip(),
            }
            errors: dict[str, str] = {}
            current_device_id = str(
                self.config_entry.options.get(
                    CONF_DEVICE_ID,
                    self.config_entry.data[CONF_DEVICE_ID],
                )
            ).strip()
            new_device_id = user_input[CONF_DEVICE_ID]
            device_id_changed = new_device_id != current_device_id
            if not new_device_id:
                errors["base"] = "invalid_device_id"
            elif not _local_config_complete(user_input):
                errors["base"] = "local_config_incomplete"
            else:
                local_host = str(user_input.get(CONF_LOCAL_HOST, "")).strip()
                local_key = str(user_input.get(CONF_LOCAL_KEY, "")).strip()
                if user_input.get(CONF_ENABLE_LOCAL_REFRESH, False):
                    refresher = TuyaLocalRefresher(
                        self.hass,
                        new_device_id,
                        local_host,
                        local_key,
                    )
                    try:
                        await refresher.async_refresh()
                        if device_id_changed:
                            await asyncio.sleep(2)
                    except TuyaLocalRefreshError:
                        errors["base"] = "local_refresh_failed"
            if not errors and device_id_changed:
                client = TuyaCloudClient(
                    async_get_clientsession(self.hass),
                    ENDPOINTS[self.config_entry.data[CONF_ENDPOINT]][1],
                    self.config_entry.data[CONF_CLIENT_ID],
                    self.config_entry.data[CONF_CLIENT_SECRET],
                    new_device_id,
                )
                try:
                    decode_status(await client.async_get_status())
                except TuyaCloudAuthError:
                    errors["base"] = "invalid_auth"
                except InvalidMeterData:
                    errors["base"] = "missing_realtime_data"
                except TuyaCloudError:
                    errors["base"] = "cannot_connect"
            if not errors:
                return self.async_create_entry(data=user_input)
            return self.async_show_form(
                step_id="init",
                data_schema=self._options_schema(user_input),
                errors=errors,
            )

        return self.async_show_form(
            step_id="init", data_schema=self._options_schema(self.config_entry.options)
        )

    def _options_schema(self, values: dict[str, Any]) -> vol.Schema:
        """Build the complete options schema."""
        current_host = str(
            values.get(
                CONF_LOCAL_HOST,
                self.config_entry.data.get(CONF_LOCAL_HOST, ""),
            )
        )
        current_key = str(
            values.get(
                CONF_LOCAL_KEY,
                self.config_entry.data.get(CONF_LOCAL_KEY, ""),
            )
        )
        current_refresh = int(
            values.get(
                CONF_REFRESH_INTERVAL,
                self.config_entry.data.get(
                    CONF_REFRESH_INTERVAL, DEFAULT_REFRESH_INTERVAL
                ),
            )
        )
        current_scan = int(
            values.get(
                CONF_SCAN_INTERVAL,
                self.config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            )
        )
        current_device_id = str(
            values.get(
                CONF_DEVICE_ID,
                self.config_entry.options.get(
                    CONF_DEVICE_ID,
                    self.config_entry.data[CONF_DEVICE_ID],
                ),
            )
        )
        current_enabled = bool(
            values.get(
                CONF_ENABLE_LOCAL_REFRESH,
                self.config_entry.data.get(
                    CONF_ENABLE_LOCAL_REFRESH,
                    bool(current_host and current_key),
                ),
            )
        )
        return vol.Schema(
            {
                vol.Required(
                    CONF_DEVICE_ID, default=current_device_id
                ): selector.TextSelector(),
                vol.Required(
                    CONF_SCAN_INTERVAL, default=current_scan
                ): _scan_interval_selector(current_scan),
                vol.Required(
                    CONF_ENABLE_LOCAL_REFRESH, default=current_enabled
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_LOCAL_HOST,
                    description={"suggested_value": current_host},
                ): selector.TextSelector(),
                vol.Optional(
                    CONF_LOCAL_KEY,
                    description={"suggested_value": current_key},
                ): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                ),
                vol.Required(
                    CONF_REFRESH_INTERVAL, default=current_refresh
                ): _refresh_interval_selector(),
            }
        )
