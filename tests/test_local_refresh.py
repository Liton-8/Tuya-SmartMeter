"""Tests for the local DP 44 refresh command."""

import pytest

from custom_components.tuya_cloud_meter.local_refresh import (
    TuyaLocalRefresher,
    TuyaLocalRefreshError,
)


class FakeDevice:
    """Capture the command sent through tinytuya."""

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs
        self.closed = False
        self.command = None

    def set_value(self, dp, value):
        self.command = (dp, value)
        return {"dps": {str(dp): value}}

    def close(self):
        self.closed = True


def test_refresh_writes_dp44_online_and_closes(monkeypatch):
    created = []

    def make_device(*args, **kwargs):
        device = FakeDevice(*args, **kwargs)
        created.append(device)
        return device

    monkeypatch.setattr(
        "custom_components.tuya_cloud_meter.local_refresh.tinytuya.Device",
        make_device,
    )

    refresher = TuyaLocalRefresher(None, "device-id", "10.0.2.201", "local-key")
    result = refresher._refresh()

    assert result == {"dps": {"44": "online"}}
    assert created[0].args == ("device-id", "10.0.2.201", "local-key")
    assert created[0].kwargs["version"] == 3.5
    assert created[0].kwargs["persist"] is False
    assert created[0].command == (44, "online")
    assert created[0].closed is True


def test_refresh_raises_tinytuya_error_and_closes(monkeypatch):
    device = FakeDevice()
    device.set_value = lambda _dp, _value: {"Err": "bad key"}
    monkeypatch.setattr(
        "custom_components.tuya_cloud_meter.local_refresh.tinytuya.Device",
        lambda *args, **kwargs: device,
    )

    refresher = TuyaLocalRefresher(None, "device-id", "host", "key")
    with pytest.raises(TuyaLocalRefreshError, match="bad key"):
        refresher._refresh()
    assert device.closed is True
