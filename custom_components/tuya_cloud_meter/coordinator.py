"""Data coordinator for the Tuya Cloud Meter integration."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import TuyaCloudAuthError, TuyaCloudError
from .decoder import InvalidMeterData, decode_status

_LOGGER = logging.getLogger(__name__)


class TuyaCloudMeterCoordinator(DataUpdateCoordinator[dict]):
    """Coordinate periodic cloud updates."""

    def __init__(self, hass, client, scan_interval: int) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="Tuya SmartMeter",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client

    async def _async_update_data(self) -> dict:
        try:
            status = await self.client.async_get_status()
            return decode_status(status)
        except TuyaCloudAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except (TuyaCloudError, InvalidMeterData) as err:
            raise UpdateFailed(str(err)) from err
