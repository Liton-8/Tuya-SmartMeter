"""Local TY52 realtime-report refresh support."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from functools import partial
from typing import TYPE_CHECKING, Any

import tinytuya

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant


class TuyaLocalRefreshError(Exception):
    """Raised when the local refresh command fails."""


class TuyaLocalRefresher:
    """Write DP 44 locally to make the meter publish DP 120."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_id: str,
        host: str,
        local_key: str,
    ) -> None:
        self._hass = hass
        self._device_id = device_id
        self._host = host
        self._local_key = local_key
        self._lock = asyncio.Lock()

    def _refresh(self) -> Any:
        device = tinytuya.Device(
            self._device_id,
            self._host,
            self._local_key,
            version=3.5,
            persist=False,
            connection_timeout=5,
            connection_retry_limit=1,
        )
        try:
            result = device.set_value(44, "online")
        except Exception as err:
            raise TuyaLocalRefreshError(str(err)) from err
        finally:
            device.close()

        if isinstance(result, dict) and "Err" in result:
            raise TuyaLocalRefreshError(str(result["Err"]))
        return result

    async def async_refresh(self) -> Any:
        """Send DP 44 without blocking Home Assistant's event loop."""
        async with self._lock:
            job: Callable[[], Any] = partial(self._refresh)
            return await self._hass.async_add_executor_job(job)
