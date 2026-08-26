"""Button platform for Tuya SmartMeter."""

from __future__ import annotations

import asyncio

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import TuyaCloudMeterRuntimeData
from .const import CONF_DEVICE_ID, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[TuyaCloudMeterRuntimeData],
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the local realtime refresh button when configured."""
    if entry.runtime_data.local_refresher is not None:
        async_add_entities([TuyaRealtimeRefreshButton(entry)])


class TuyaRealtimeRefreshButton(ButtonEntity):
    """Manually request a fresh DP 120 reporting window."""

    _attr_has_entity_name = True
    _attr_translation_key = "refresh_realtime_data"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:refresh"

    def __init__(self, entry: ConfigEntry[TuyaCloudMeterRuntimeData]) -> None:
        self._entry = entry
        device_id = entry.data[CONF_DEVICE_ID]
        self._attr_unique_id = f"{device_id}_refresh_realtime_data"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            manufacturer="Tuya",
            model="TY52-2068",
            name=entry.title,
        )

    async def async_press(self) -> None:
        """Write DP 44 and then fetch the newly reported cloud value."""
        refresher = self._entry.runtime_data.local_refresher
        if refresher is None:
            return
        await refresher.async_refresh()
        await asyncio.sleep(2)
        await self._entry.runtime_data.coordinator.async_request_refresh()
