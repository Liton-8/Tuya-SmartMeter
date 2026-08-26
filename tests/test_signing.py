"""Tests for Tuya request signing."""

from custom_components.tuya_cloud_meter.api import TuyaCloudClient


def test_string_to_sign_empty_get():
    assert TuyaCloudClient._string_to_sign("GET", "/v1.0/token?grant_type=1") == (
        "GET\n"
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\n"
        "\n"
        "/v1.0/token?grant_type=1"
    )
