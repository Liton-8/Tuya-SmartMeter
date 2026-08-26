"""Decode the TY52-2068 cloud status payload."""

from __future__ import annotations

import base64
from numbers import Real
from typing import Any

from .const import (
    DP_FLOW_DIRECTION,
    DP_FORWARD_ENERGY_TOTAL,
    DP_REALTIME_DATA,
    DP_REVERSE_ENERGY_TOTAL,
)


class InvalidMeterData(ValueError):
    """Raised when the meter status cannot be decoded."""


def decode_realtime_data(value: Any) -> dict[str, float]:
    """Decode the 13-byte TY52-2068 DP 120 payload."""
    if not isinstance(value, str):
        raise InvalidMeterData("DP real_time_data is not a Base64 string")

    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as err:
        raise InvalidMeterData("DP real_time_data is invalid Base64") from err

    if len(raw) != 13:
        raise InvalidMeterData(f"DP real_time_data has {len(raw)} bytes; expected 13")

    return {
        "voltage": int.from_bytes(raw[1:3], "big") / 10,
        "current": int.from_bytes(raw[3:6], "big") / 100,
        "active_power": int.from_bytes(raw[6:9], "big") / 10,
        "supply_frequency": int.from_bytes(raw[9:11], "big") / 10,
        "power_factor": raw[11] / 100,
    }


def decode_status(status: list[dict[str, Any]]) -> dict[str, Any]:
    """Decode a Tuya device-status response into entity values."""
    by_code = {
        item.get("code"): item.get("value")
        for item in status
        if isinstance(item, dict) and isinstance(item.get("code"), str)
    }
    by_dp_id = {
        str(item.get("dp_id", item.get("dpId"))): item.get("value")
        for item in status
        if isinstance(item, dict) and item.get("dp_id", item.get("dpId")) is not None
    }
    realtime_data = by_code.get(DP_REALTIME_DATA, by_dp_id.get("120"))
    if realtime_data is None:
        raise InvalidMeterData("Tuya Cloud response does not contain real_time_data")

    decoded: dict[str, Any] = decode_realtime_data(realtime_data)
    decoded["power_flow_direction"] = by_code.get(DP_FLOW_DIRECTION, by_dp_id.get("52"))

    forward_energy = by_code.get(DP_FORWARD_ENERGY_TOTAL, by_dp_id.get("1"))
    reverse_energy = by_code.get(DP_REVERSE_ENERGY_TOTAL, by_dp_id.get("2"))
    if isinstance(forward_energy, Real) and not isinstance(forward_energy, bool):
        decoded["forward_energy_total"] = forward_energy / 100
    if isinstance(reverse_energy, Real) and not isinstance(reverse_energy, bool):
        decoded["reverse_energy_total"] = reverse_energy / 100
    return decoded
