"""Tuya Cloud Meter integration."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_interval

from .api import TuyaCloudClient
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
    DEFAULT_REFRESH_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    ENDPOINTS,
)
from .coordinator import TuyaCloudMeterCoordinator
from .local_refresh import TuyaLocalRefresher, TuyaLocalRefreshError

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.BUTTON]


@dataclass
class TuyaCloudMeterRuntimeData:
    """Runtime objects stored on the config entry."""

    coordinator: TuyaCloudMeterCoordinator
    local_refresher: TuyaLocalRefresher | None
    cancel_local_refresh: Callable[[], None] | None


TuyaCloudMeterConfigEntry = ConfigEntry[TuyaCloudMeterRuntimeData]


async def async_setup_entry(
    hass: HomeAssistant, entry: TuyaCloudMeterConfigEntry
) -> bool:
    """Set up Tuya Cloud Meter from a config entry."""
    device_id = str(
        entry.options.get(CONF_DEVICE_ID, entry.data[CONF_DEVICE_ID])
    ).strip()
    endpoint = ENDPOINTS[entry.data[CONF_ENDPOINT]][1]
    client = TuyaCloudClient(
        async_get_clientsession(hass),
        endpoint,
        entry.data[CONF_CLIENT_ID],
        entry.data[CONF_CLIENT_SECRET],
        device_id,
    )
    scan_interval = int(
        entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
    )
    coordinator = TuyaCloudMeterCoordinator(hass, client, scan_interval)

    local_host = str(
        entry.options.get(CONF_LOCAL_HOST, entry.data.get(CONF_LOCAL_HOST, ""))
    ).strip()
    local_key = str(
        entry.options.get(CONF_LOCAL_KEY, entry.data.get(CONF_LOCAL_KEY, ""))
    ).strip()
    local_refresh_enabled = bool(
        entry.options.get(
            CONF_ENABLE_LOCAL_REFRESH,
            entry.data.get(
                CONF_ENABLE_LOCAL_REFRESH,
                bool(local_host and local_key),
            ),
        )
    )
    local_refresher = None
    cancel_local_refresh = None
    if local_refresh_enabled and local_host and local_key:
        local_refresher = TuyaLocalRefresher(
            hass,
            device_id,
            local_host,
            local_key,
        )
        try:
            await local_refresher.async_refresh()
            await asyncio.sleep(2)
        except TuyaLocalRefreshError as err:
            _LOGGER.warning("Initial local realtime refresh failed: %s", err)

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = TuyaCloudMeterRuntimeData(
        coordinator,
        local_refresher,
        cancel_local_refresh,
    )

    if local_refresher is not None:
        refresh_interval = int(
            entry.options.get(
                CONF_REFRESH_INTERVAL,
                entry.data.get(CONF_REFRESH_INTERVAL, DEFAULT_REFRESH_INTERVAL),
            )
        )

        async def _async_periodic_refresh(_now) -> None:
            try:
                await local_refresher.async_refresh()
            except TuyaLocalRefreshError as err:
                _LOGGER.warning("Periodic local realtime refresh failed: %s", err)

        cancel_local_refresh = async_track_time_interval(
            hass,
            _async_periodic_refresh,
            timedelta(seconds=refresh_interval),
        )
        entry.runtime_data.cancel_local_refresh = cancel_local_refresh

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: TuyaCloudMeterConfigEntry
) -> bool:
    """Unload a config entry."""
    if entry.runtime_data.cancel_local_refresh is not None:
        entry.runtime_data.cancel_local_refresh()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
