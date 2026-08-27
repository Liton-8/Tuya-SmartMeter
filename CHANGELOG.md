# Changelog

## 1.2.0

- Allow the Tuya Device ID to be edited from the integration options.
- Validate a changed Device ID against both local refresh and Tuya Cloud.
- Preserve existing Home Assistant entity IDs and history after meter resets.

## 1.1.2

- Allow the saved local IP address and Local Key to be cleared permanently.
- Stop the options form from restoring empty fields from the original entry data.

## 1.1.1

- Add an explicit switch for enabling or disabling local DP 44 refresh.
- Keep saved local credentials when refresh is disabled.
- Fix local credentials being restored after users tried to clear the fields.

## 1.1.0

- Add optional local DP 44 refresh using the meter IP address and Local Key.
- Add an independently configurable 10–3600 second realtime refresh interval.
- Add a manual realtime refresh button for testing and recovery.
- Keep cloud polling and local reporting refresh intervals independent.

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
