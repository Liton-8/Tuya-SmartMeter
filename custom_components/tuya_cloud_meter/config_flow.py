"""Config flow for Tuya Cloud Meter."""

from __future__ import annotations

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
    CONF_ENDPOINT,
    CONF_SCAN_INTERVAL,
    DEFAULT_ENDPOINT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    ENDPOINTS,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)
from .decoder import InvalidMeterData, decode_status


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


class TuyaCloudMeterConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Tuya Cloud Meter."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle initial configuration."""
        errors: dict[str, str] = {}
        if user_input is not None:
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
            return self.async_create_entry(data=user_input)

        current = int(
            self.config_entry.options.get(
                CONF_SCAN_INTERVAL,
                self.config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            )
        )
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL, default=current
                ): _scan_interval_selector(current)
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
