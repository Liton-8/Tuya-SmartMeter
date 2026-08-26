"""Tuya Cloud Meter integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import TuyaCloudClient
from .const import (
    CONF_CLIENT_ID,
    CONF_CLIENT_SECRET,
    CONF_DEVICE_ID,
    CONF_ENDPOINT,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    ENDPOINTS,
)
from .coordinator import TuyaCloudMeterCoordinator

PLATFORMS = [Platform.SENSOR]


@dataclass
class TuyaCloudMeterRuntimeData:
    """Runtime objects stored on the config entry."""

    coordinator: TuyaCloudMeterCoordinator


TuyaCloudMeterConfigEntry = ConfigEntry[TuyaCloudMeterRuntimeData]


async def async_setup_entry(
    hass: HomeAssistant, entry: TuyaCloudMeterConfigEntry
) -> bool:
    """Set up Tuya Cloud Meter from a config entry."""
    endpoint = ENDPOINTS[entry.data[CONF_ENDPOINT]][1]
    client = TuyaCloudClient(
        async_get_clientsession(hass),
        endpoint,
        entry.data[CONF_CLIENT_ID],
        entry.data[CONF_CLIENT_SECRET],
        entry.data[CONF_DEVICE_ID],
    )
    scan_interval = int(
        entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
    )
    coordinator = TuyaCloudMeterCoordinator(hass, client, scan_interval)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = TuyaCloudMeterRuntimeData(coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: TuyaCloudMeterConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
