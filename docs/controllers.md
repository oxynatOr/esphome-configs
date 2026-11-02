# Controllers

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)

The PID fan (or heater) controller from `hardware/controllers/`. Every fan is its own sub-device in Home Assistant (*Fan 1*, *Fan 2*, ...), so the 26 entities of
one controller do not pile up on the main device. Entity names inside a sub-device are short (*Duty Cycle*, *Fan Speed*).

> [!NOTE]
> Not confirmed with the files of this repository yet. The controller was ported from an older config of the owner and is being tested again.
> `python scripts/check.py --esphome` passes for `examples/pid-fan-esp32-two-fans.yaml`, `examples/pid-fan-rp2040.yaml` and `examples/pid-autotune-esp32.yaml`.
> The default Kp, Ki and Kd were tuned for one setup: run the autotune for yours.

## Before you start

- [ ] this repository is cloned into your ESPHome folder as `esphome-configs/` (see the [README](../README.md#use-it-from-your-own-esphome-folder))
- [ ] a temperature sensor with the id `pid_fan_temperature_source` (or another id that you pass as `pid_fan_source_sensor`), for example from Home Assistant
- [ ] a PWM fan on a free pin; for the speed readout a fan with a tachometer wire

## Files

| File | Purpose |
| --- | --- |
| `hardware/controllers/pid-fan.yaml` | The controller: sub-device, `pid` climate, PID term sensors, tuning numbers, status text and the tachometer. Include it once per fan with `vars:`. |
| `hardware/controllers/fan-pwm-ledc.yaml` | 25 kHz PWM output on an ESP32 (LEDC) with start/stop hysteresis, id `fan<N>_speed` |
| `hardware/controllers/fan-pwm-rp2040.yaml` | The same output on the RP2040 |
| `hardware/controllers/pid-autotune.yaml` | Temporary: use it instead of `pid-fan.yaml` to find Kp, Ki and Kd |
| `examples/pid-fan-esp32-two-fans.yaml` | Two fans on one ESP32 |
| `examples/pid-fan-rp2040.yaml`, `examples/pid-autotune-esp32.yaml` | One fan on an RP2040, and the autotune |

## ESPHome config

One fan on an ESP32, with the temperature from Home Assistant:

```yaml
sensor:
  - platform: homeassistant
    id: pid_fan_temperature_source
    entity_id: sensor.rack_temperature

packages:
  i18n: !include esphome-configs/i18n/en.yaml
  pwm: !include esphome-configs/hardware/controllers/fan-pwm-ledc.yaml
  fan: !include esphome-configs/hardware/controllers/pid-fan.yaml
```

Two fans: every instance gets its own `pid_fan_id` and pins, and the modules are included with `file:` and `vars:`.
`fan_temp_1` and `fan_temp_2` are the ids of your two temperature sensors:

```yaml
packages:
  i18n: !include esphome-configs/i18n/en.yaml
  pwm_1: !include
    file: esphome-configs/hardware/controllers/fan-pwm-ledc.yaml
    vars:
      pid_fan_id: "1"
      pid_fan_pwm_pin: GPIO18
  fan_1: !include
    file: esphome-configs/hardware/controllers/pid-fan.yaml
    vars:
      pid_fan_id: "1"
      pid_fan_name: Rack fan
      pid_fan_source_sensor: fan_temp_1
      pid_fan_tacho_pin: GPIO19
  pwm_2: !include
    file: esphome-configs/hardware/controllers/fan-pwm-ledc.yaml
    vars:
      pid_fan_id: "2"
      pid_fan_pwm_pin: GPIO21
  fan_2: !include
    file: esphome-configs/hardware/controllers/pid-fan.yaml
    vars:
      pid_fan_id: "2"
      pid_fan_name: Rack fan
      pid_fan_source_sensor: fan_temp_2
      pid_fan_tacho_pin: GPIO22
```

For an RP2040 use `fan-pwm-rp2040.yaml` and `hardware/boards/rp2040.yaml`. For a heater set `pid_fan_type: HEAT` and `pid_fan_output_key: heat_output`.

## Pins and outputs

| Function | Default | Source |
| --- | --- | --- |
| PWM output, ESP32 | `GPIO18` (`pid_fan_pwm_pin`) | `fan-pwm-ledc.yaml`, not confirmed |
| PWM output, RP2040 | `GPIO14` (`pid_fan_pwm_pin`) | `fan-pwm-rp2040.yaml`, not confirmed |
| Tachometer | `GPIO19` (`pid_fan_tacho_pin`), 2 pulses per revolution | `pid-fan.yaml`, not confirmed |

The default pins are valid on an ESP32 (`esp32dev`); on a C3 pick pins from 0 to 21 (the pulse counter rejects `GPIO22`).

The PWM runs at 25 kHz (`pid_fan_pwm_frequency`) between `pid_fan_min_power` 0.18 and `pid_fan_max_power` 1.0. Set `pid_fan_pwm_inverted: "true"` for an open-drain
transistor stage. The `fan<N>_speed` output switches the fan on above 6 % and off below 2 %, so a fan does not stutter around its minimum speed. On the ESP32 the output is
fully off at 0 % (`pid_fan_zero_means_zero`).

## Substitutions

| Name | Default | Meaning |
| --- | --- | --- |
| `pid_fan_id` / `pid_fan_name` | `1` / `Fan` | Sub-device *Fan 1* and the ids `fan1_*`; one value per instance |
| `pid_fan_type` / `pid_fan_output_key` | `COOL` / `cool_output` | `HEAT` and `heat_output` for a heater |
| `pid_fan_source_sensor` | `pid_fan_temperature_source` | Id of the controlled temperature sensor |
| `pid_fan_target_temperature` | `35.0` | Start value of the target in °C (the slider runs from 0 to 60 in steps of 0.5) |
| `pid_fan_kp` / `pid_fan_ki` / `pid_fan_kd` | `0.4946` / `0.00487` / `12.563` | Start values of the gains |
| `pid_fan_min_integral` / `pid_fan_max_integral` | `-1.0` / `0.0` | Limits of the integral term |
| `pid_fan_output_samples` / `pid_fan_derivative_samples` | `5` / `5` | Averaging of output and derivative |
| `pid_fan_threshold_high` / `pid_fan_threshold_low` | `0.5` / `-0.5` | Dead band around the target in K |
| `pid_fan_kp_x` / `pid_fan_ki_x` / `pid_fan_kd_x` | `0.0` / `0.13` / `0.0` | Multipliers that apply inside the dead band |
| `pid_fan_deadband_output_samples` | `15` | Output averaging inside the dead band |
| `pid_fan_rpm_update_interval` | `5s` | Interval of the speed readout |

## Entities

All entities belong to the sub-device. The numbers are stored in flash and take effect at once, so you can tune a running controller from Home Assistant.
The substitutions above only give the start values.

| Group | Entities |
| --- | --- |
| Control | *Climate PID* (target and current temperature, mode) |
| Tuning (config) | *Proportional Gain (Kp)*, *Integral Gain (Ki)*, *Derivative Gain (Kd)*, the three *Deadband ... Multiplier* numbers, *Deadband Threshold High/Low*, *Minimal/Maximal Integral*, *Output/Derivative/Deadband Output Samples* |
| Diagnostics | *Duty Cycle*, *Resulting value*, *Calculated Error*, *Proportional/Integral/Derivative term*, *Proportional/Integral/Differential factor*, *is in deadband*, *PID Controller Status* |
| Fan | *Fan Speed* in RPM |

## Find Kp, Ki and Kd (autotune)

Run the autotune once per setup (fan, sensor and airflow decide the values):

1. **Swap the files:** include `pid-autotune.yaml` instead of `pid-fan.yaml`. It creates the same sub-device and an *Autotune PID* climate with all gains at 0.
2. **Set the target** with `pid_fan_autotune_target_temperature` (default `30.0`) high enough above the idle temperature that the fan has to work.
3. **Flash** and press *Start autotune*. *Autotune status* shows `Running - see the log`.
4. **Wait** for `State: Succeeded` in the log and read the suggested `kp`, `ki` and `kd`.
5. **Swap back:** use `pid-fan.yaml` again with `pid_fan_kp`, `pid_fan_ki` and `pid_fan_kd` set to the values from the log, and flash.

`pid_fan_autotune_noiseband` (0.25) and the output limits `pid_fan_autotune_positive_output` / `pid_fan_autotune_negative_output` (`100%` / `-100%`) are the usual autotune
settings of ESPHome's PID climate.

## Notes

- **Do not include both** `pid-fan.yaml` and `pid-autotune.yaml` for the same `pid_fan_id`; they define the same ids.
- **One PWM module per fan.** `fan-pwm-*.yaml` and `pid-fan.yaml` share `pid_fan_id`; pass the same value to both.
- **The dead band** is a quiet zone around the target. Inside it the gains are scaled by the three multipliers; see the PID climate documentation of ESPHome for the details.

---

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)
