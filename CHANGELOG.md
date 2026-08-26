# Changelog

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
