# Changelog

## 1.0.4

- Add forward and reverse cumulative energy sensors with 0.01 kWh resolution.
- Add Home Assistant energy device classes and `total_increasing` state classes.
- Set display precision according to each field's actual raw resolution.

## 1.0.3

- Display power-flow states as `正向` and `反向` in Simplified Chinese.
- Model power flow as a Home Assistant enum sensor while retaining stable
  `forward` and `reverse` backend states for automations.

## 1.0.2

- Correct TY52 current scaling from `0.001 A` to `0.01 A` per raw unit.
- Correct active-power scaling from `0.01 W` to `0.1 W` per raw unit.

## 1.0.1

- Read custom Raw DP values from the Tuya thing-shadow properties API.
- Keep the standard and legacy device-status APIs as fallbacks.
- Accept both `dp_id` and `dpId` in cloud property responses.

## 1.0.0

- Initial HACS-compatible release.
- Read TY52-2068 `real_time_data` (DP 120) through Tuya Cloud.
- Expose voltage, current, active power, frequency, power factor, and flow direction.
- Allow a configurable 10–3600 second polling interval.
- Add English and Simplified Chinese translations.
