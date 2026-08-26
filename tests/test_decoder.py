"""Tests for TY52 decoding."""

import pytest

from custom_components.tuya_cloud_meter.decoder import (
    InvalidMeterData,
    decode_realtime_data,
    decode_status,
)


def test_decode_sample_one():
    assert decode_realtime_data("AgkPAAGRAB2wAfRR9A==") == {
        "voltage": 231.9,
        "current": 4.01,
        "active_power": 760.0,
        "supply_frequency": 50.0,
        "power_factor": 0.81,
    }


def test_decode_sample_two():
    assert decode_realtime_data("AgjVAAGLAA/gAfQtAA==") == {
        "voltage": 226.1,
        "current": 3.95,
        "active_power": 406.4,
        "supply_frequency": 50.0,
        "power_factor": 0.45,
    }


def test_decode_status_direction():
    result = decode_status(
        [
            {"code": "real_time_data", "value": "AgkPAAGRAB2wAfRR9A=="},
            {"code": "flow_direction", "value": "forward"},
        ]
    )
    assert result["power_flow_direction"] == "forward"


def test_decode_shadow_properties_by_dp_id():
    result = decode_status(
        [
            {"dp_id": 120, "value": "AgjVAAGLAA/gAfQtAA=="},
            {"dpId": 52, "value": "reverse"},
        ]
    )
    assert result["voltage"] == 226.1
    assert result["active_power"] == 406.4
    assert result["power_flow_direction"] == "reverse"


def test_rejects_missing_dp120():
    with pytest.raises(InvalidMeterData):
        decode_status([])
