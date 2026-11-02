# Plugs and meters

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)

Devices from `hardware/plugs/` and `hardware/meters/` that need only a short description. Larger ones have their own page:
the [Plug S](plug-s-rev3.md) (its protection, add-ons and LED logic are shared with the Plug M) and the [Power Strip](power-strip-rev4.md).
The class of a device is the folder it lives in under `hardware/`, see [Conventions](../CONVENTIONS.md#documents).

> [!NOTE]
> None of the devices on this page has been confirmed with these configs yet. They were ported from older configs and are being tested again one by one.
> Everything below is read from the files, not measured. `python scripts/check.py --esphome` passes for all of them.

| Device | Chip | Meter | Project | Section |
| --- | --- | --- | --- | --- |
| Shelly Plug S Gen3 | ESP32-C3 | BL0942 | `projects/plug-s/rev3.yaml` | [own page](plug-s-rev3.md) |
| Shelly Plug M Gen3 | ESP32-C3 | BL0942 | `projects/plug-m/rev3.yaml` | [below](#shelly-plug-m-gen3) |
| Shelly Power Strip 4 Gen4 | ESP32-C6 | ADE7953 | `projects/power-strip/rev4.yaml` | [own page](power-strip-rev4.md) |
| Shelly PM Mini Gen3 | ESP32-C3 | BL0942 | `projects/pm-mini/rev3.yaml` | [below](#shelly-pm-mini-gen3) |
| NOUS A1T | ESP8266 | HLW8012 / BL0937 | `projects/nous-a1t/rev1.yaml` | [below](#nous-a1t) |
| Gosund SP1 | ESP8285 | HLW8012 / BL0937 | `projects/gosund-sp1/rev1.yaml` | [below](#gosund-sp1) |
| Meross-style plug | ESP8266 | CSE7766 | `projects/meross-cse7766/rev1.yaml` | [below](#meross-style-plug-cse7766) |

## Shelly Plug M Gen3

The Plug M shares the protection, staggered restart, status logic and add-ons with the [Plug S](plug-s-rev3.md). It has a single RGB LED instead of the LED ring
and no usable button, so there are no gestures and no child lock: a latched fault is cleared by switching *Fault Lock* off in Home Assistant.

### Files

| File | Purpose |
| --- | --- |
| `projects/plug-m/rev3.yaml` | Adoptable device: protection, status LED, energy counters, calibration, diagnostics and the night, auto-off and diagnostics add-ons |
| `projects/plug-m/rev3-full.yaml` | Adoptable device: the above plus the failsafe add-on (a different project name, so a different device in the dashboard) |
| `hardware/plugs/plug-m/rev3.yaml` | Hardware: board, relay, RGB LED, BL0942, NTC |
| `hardware/plugs/plug-m/led-status.yaml` | Effects Live Current, Live Power, Live Temperature and the fault, warning and status colours on the RGB LED |
| `hardware/plugs/plug-m/zero-cross.yaml` | Optional: zero-cross switching of the relay (third-party component [esphome-shelly_zx_switch](https://github.com/oxynatOr/esphome-shelly_zx_switch)) |
| `hardware/plugs/plug-m/ota-stock-layout.yaml` | Optional: Shelly's partition table, for the install over OTA from the stock firmware |

### ESPHome config

```yaml
substitutions:
  plug_max_current: "12"

packages:
  plug: !include esphome-configs/projects/plug-m/rev3.yaml
```

All `plug_*` substitutions are listed on the [Plug S page](plug-s-rev3.md#substitutions).

### Pins

| Function | Pin | Source |
| --- | --- | --- |
| Relay | `GPIO0` | hardware file, not confirmed |
| BL0942 TX / RX | `GPIO4` / `GPIO5` | hardware file, not confirmed |
| NTC (B constant 3950, 12 dB) | `GPIO1` | hardware file, not confirmed |
| RGB LED red / green / blue (PWM 1 kHz, inverted) | `GPIO18` / `GPIO10` / `GPIO19` | hardware file, not confirmed |

### Flash it

Installing over the network from the stock firmware is done with free-shelly-ota. Its
[PlugMG3 device page](https://github.com/oxynatOr/free-shelly-ota/blob/main/docs/devices/PlugMG3.md) has the commands, the log lines and the way back.
This repository adds the partition table of the stock firmware as a package:

```yaml
packages:
  plug: !include esphome-configs/projects/plug-m/rev3.yaml
  ota_layout: !include esphome-configs/hardware/plugs/plug-m/ota-stock-layout.yaml
```

## Shelly PM Mini Gen3

A power meter without a relay: voltage, current, power, energy and frequency from the BL0942, the chip temperature from an NTC, one button and the status LED.

### Files

| File | Purpose |
| --- | --- |
| `projects/pm-mini/rev3.yaml` | Adoptable device: energy counters and diagnostics |
| `hardware/meters/pm-mini/rev3.yaml` | Hardware: board, BL0942, NTC, status LED, button |

### ESPHome config

```yaml
packages:
  meter: !include esphome-configs/projects/pm-mini/rev3.yaml
```

### Pins

| Function | Pin | Source |
| --- | --- | --- |
| BL0942 TX / RX | `GPIO6` / `GPIO7` | hardware file, not confirmed |
| NTC (B constant 3350, 12 dB) | `GPIO3` | hardware file, not confirmed |
| Status LED (inverted) | `GPIO0` | hardware file, not confirmed |
| Button (pull-up, inverted) | `GPIO1` | hardware file, not confirmed |

### Notes for this device

- **Flash size is an assumption.** The hardware file uses 4 MB (`pm_mini_flash_size`); verify it on your unit before you flash.
- **The meter is not calibrated.** The BL0942 reference values are the ESPHome defaults. Calibrate with `hardware/power-monitoring/bl0942-calibration.yaml`.
- **OTA from the stock firmware:** the free-shelly-ota device page is [MiniPMG3](https://github.com/oxynatOr/free-shelly-ota/blob/main/docs/devices/MiniPMG3.md).
  This repository has no `ota-stock-layout.yaml` for the PM Mini yet.

## NOUS A1T

Smart plug with an ESP8266, a relay, one button, a status LED and an HLW8012 / BL0937 meter.

### Files

| File | Purpose |
| --- | --- |
| `projects/nous-a1t/rev1.yaml` | Adoptable device: energy counters and diagnostics |
| `hardware/plugs/nous-a1t/rev1.yaml` | Hardware: board, relay, button, LED, meter, supply voltage sensor |

### ESPHome config

```yaml
substitutions:
  nous_a1t_restore_mode: RESTORE_DEFAULT_OFF

packages:
  plug: !include esphome-configs/projects/nous-a1t/rev1.yaml
```

### Pins

| Function | Pin | Source |
| --- | --- | --- |
| Relay | `GPIO14` | hardware file, not confirmed |
| Button (pull-up) | `GPIO0` | hardware file, not confirmed |
| Status LED (inverted) | `GPIO13` | hardware file, not confirmed |
| HLW8012 SEL / CF / CF1 | `GPIO12` / `GPIO4` / `GPIO5` | hardware file, not confirmed |

### Notes for this device

- **Relay state after power loss** follows `nous_a1t_restore_mode` (default `RESTORE_DEFAULT_ON`).
- **The meter is not calibrated.** `hlw8012_*` keeps the ESPHome example values; calibrate your unit and keep the numbers in your own device config.

## Gosund SP1

Smart plug with an ESP8285, a relay, one button, a blue state LED, a red status LED and an HLW8012 / BL0937 meter, plus an overload cutoff.

### Files

| File | Purpose |
| --- | --- |
| `projects/gosund-sp1/rev1.yaml` | Adoptable device: energy counters, overload cutoff and diagnostics |
| `hardware/plugs/gosund-sp1/rev1.yaml` | Hardware: board, relay, button, both LEDs, meter |

### ESPHome config

```yaml
substitutions:
  cutoff_max_current: "10"
  cutoff_max_power: "2300"

packages:
  plug: !include esphome-configs/projects/gosund-sp1/rev1.yaml
```

### Pins

| Function | Pin | Source |
| --- | --- | --- |
| Relay | `GPIO14` | [devices.esphome.io](https://devices.esphome.io/devices/Gosund-SP1), not confirmed |
| Button (inverted) | `GPIO3` | [devices.esphome.io](https://devices.esphome.io/devices/Gosund-SP1), not confirmed |
| Blue LED (PWM, inverted) / red LED (inverted) | `GPIO1` / `GPIO13` | [devices.esphome.io](https://devices.esphome.io/devices/Gosund-SP1), not confirmed |
| HLW8012 SEL / CF / CF1 | `GPIO12` / `GPIO4` / `GPIO5` | [devices.esphome.io](https://devices.esphome.io/devices/Gosund-SP1), not confirmed |

### Notes for this device

- **Calibration values come from the web.** `hlw8012_current_resistor` 0.00221 and `hlw8012_voltage_divider` 871 were taken from the page above; calibrate your own unit.
- **Overload cutoff.** The relay switches off above `cutoff_max_current` (A) or `cutoff_max_power` (W) and Home Assistant gets a notification
  (`hardware/plugs/common/overload-cutoff.yaml`). There is no temperature sensor on this plug.
- **Pins are substitutions** (`gosund_sp1_relay_pin`, `gosund_sp1_button_pin`, `gosund_sp1_blue_led_pin`, `gosund_sp1_red_led_pin`) in case your revision differs.

## Meross-style plug (CSE7766)

Smart plug with an ESP8266, a CSE7766 meter on the UART, a relay, one button and a red and a green LED, plus an overload cutoff.

> [!WARNING]
> The model is unverified. This was a loose `plug-meross.yaml` of the old configs; check every pin against your unit before you flash it.

### Files

| File | Purpose |
| --- | --- |
| `projects/meross-cse7766/rev1.yaml` | Adoptable device: energy counters, overload cutoff and diagnostics |
| `hardware/plugs/meross-cse7766/rev1.yaml` | Hardware: board, relay, button, both LEDs, CSE7766 |

### ESPHome config

```yaml
packages:
  plug: !include esphome-configs/projects/meross-cse7766/rev1.yaml
```

### Pins

| Function | Pin | Source |
| --- | --- | --- |
| Relay | `GPIO13` | hardware file, not confirmed |
| Button (inverted) | `GPIO5` | hardware file, not confirmed |
| Red / green LED (both inverted) | `GPIO4` / `GPIO14` | hardware file, not confirmed |
| CSE7766 RX (4800 baud, even parity) | `GPIO3` | `hardware/power-monitoring/cse7766.yaml`, not confirmed |

### Notes for this device

- **The readings are uncalibrated.** `!extend` cannot reach the sub-sensors of the CSE7766; add a `platform: copy` sensor with `source_id: bcurrent` (or `bvoltage`, `bpower`) and `calibrate_linear` filters if they are off.
- **Overload cutoff:** same as for the Gosund SP1 (`cutoff_max_current`, `cutoff_max_power`).
- **Pins are substitutions** (`meross_relay_pin`, `meross_button_pin`, `meross_led_red_pin`, `meross_led_green_pin`).

---

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)
