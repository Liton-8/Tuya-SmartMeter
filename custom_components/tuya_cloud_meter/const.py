"""Constants for the Tuya Cloud Meter integration."""

from typing import Final

DOMAIN: Final = "tuya_cloud_meter"

CONF_CLIENT_ID: Final = "client_id"
CONF_CLIENT_SECRET: Final = "client_secret"
CONF_DEVICE_ID: Final = "device_id"
CONF_ENDPOINT: Final = "endpoint"
CONF_SCAN_INTERVAL: Final = "scan_interval"
CONF_LOCAL_HOST: Final = "local_host"
CONF_LOCAL_KEY: Final = "local_key"
CONF_ENABLE_LOCAL_REFRESH: Final = "enable_local_refresh"
CONF_REFRESH_INTERVAL: Final = "refresh_interval"

DEFAULT_SCAN_INTERVAL: Final = 30
MIN_SCAN_INTERVAL: Final = 10
MAX_SCAN_INTERVAL: Final = 3600

DEFAULT_REFRESH_INTERVAL: Final = 30
MIN_REFRESH_INTERVAL: Final = 10
MAX_REFRESH_INTERVAL: Final = 3600

DEFAULT_ENDPOINT: Final = "cn"
ENDPOINTS: Final = {
    "cn": ("China", "https://openapi.tuyacn.com"),
    "us_west": ("Western America", "https://openapi.tuyaus.com"),
    "us_east": ("Eastern America", "https://openapi-ueaz.tuyaus.com"),
    "eu_central": ("Central Europe", "https://openapi.tuyaeu.com"),
    "eu_west": ("Western Europe", "https://openapi-weaz.tuyaeu.com"),
    "india": ("India", "https://openapi.tuyain.com"),
    "singapore": ("Singapore", "https://openapi-sg.iotbing.com"),
}

DP_REALTIME_DATA: Final = "real_time_data"
DP_FLOW_DIRECTION: Final = "flow_direction"
DP_FORWARD_ENERGY_TOTAL: Final = "forward_energy_total"
DP_REVERSE_ENERGY_TOTAL: Final = "reverse_energy_total"
