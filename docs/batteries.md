# Batteries

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)

The Pytes E-Box battery from `hardware/batteries/`. Every battery is its own sub-device in Home Assistant (*Battery 1*, *Battery 2*, ...) with 167 entities:
16 cells with 8 entities each, and 39 values and status texts for the battery itself. Entity names inside a sub-device are short (*Voltage*, *Cell 3 Voltage*).

> [!NOTE]
> Not confirmed with the files of this repository yet. The module is generated from the component's entity list and is being tested again.
> The component itself reports the E-Box models E-BOX-48100R-C, E-BOX-48100V-D (V5) and E-BOX-48100R TE as tested on hardware; see its README.
> `python scripts/check.py --esphome` passes for the module.

## Before you start

- [ ] an ESP32 with a free UART; the component is documented for an ESP32-C3 on `GPIO5` (TX) and `GPIO6` (RX)
- [ ] an RS232 transceiver (MAX3232) between the ESP and the battery's **Console** port; never connect the RJ45 pins directly to an ESP pin
- [ ] this repository cloned into your ESPHome folder as `esphome-configs/` (see the [README](../README.md#use-it-from-your-own-esphome-folder))

## Files

| File | Purpose |
| --- | --- |
| `hardware/batteries/pytes-e-box.yaml` | One battery as a sub-device: the cells and the battery values. Generated, include it once per battery with `vars:`. |
| `scripts/gen-pytes-e-box.py` | Generates the file above and the `txt_pytes_*` keys in `i18n/en.yaml`. Change the script, not the file. |

The component, the UART protocol and the wiring are in [oxynatOr/esphome-pytes_e_box](https://github.com/oxynatOr/esphome-pytes_e_box) (hardware guide `documentation/PCB.md`).
This repository only adds the entities. The component has no release tags yet, so the example pins a commit.

## ESPHome config

Two batteries on one hub (the same config as a ready file: `examples/pytes-e-box.yaml`, checked by `check.py --esphome`). The console port is RS232 at 115200 baud, 8N1, and the component rejects other settings:

```yaml
external_components:
  - source: github://oxynatOr/esphome-pytes_e_box@61136c556cac6b1ba48553fff0a0a64d0ad31994
    components: [ pytes_e_box ]

uart:
  id: uart01
  tx_pin: GPIO5
  rx_pin: GPIO6
  baud_rate: 115200
  rx_buffer_size: 1024

pytes_e_box:
  - id: pytes_e_box_hub
    uart_id: uart01
    batteries: 2
    update_interval: 30s
    poll_timeout: 4s

packages:
  i18n: !include esphome-configs/i18n/en.yaml
  battery_1: !include
    file: esphome-configs/hardware/batteries/pytes-e-box.yaml
    vars:
      pytes_battery_num: "1"
  battery_2: !include
    file: esphome-configs/hardware/batteries/pytes-e-box.yaml
    vars:
      pytes_battery_num: "2"
```

`batteries:` on the hub is the number of batteries (1 to 16); battery 1 is the master, the others are reached through it. For the system totals
(`connected`, `error_count`, `total_power`, `total_current`, `average_soc`) add the options to the hub as described in the component README.

## Substitutions

| Name | Default | Meaning |
| --- | --- | --- |
| `pytes_e_box_id` | `pytes_e_box_hub` | Id of the hub |
| `pytes_battery_num` | `1` | Battery number; the sub-device is *Battery 1* and its id `battery_1` |
| `pytes_battery_prefix` | `Battery` | Name of the sub-device without the number |
| `pytes_cell_prefix` | `Cell` | Prefix of the cell entities (*Cell 3 Voltage*) |

## Entities

| Level | Numbers | Texts |
| --- | --- | --- |
| Per cell (16 cells) | Voltage, Temperature, Coulomb, Current | Base State, Voltage State, Current State, Temperature State |
| Battery | Voltage, Current, State of Charge, Temperature, Temperature Low/High, Voltage Low/High, Work Status, SOC Voltage, Total/Real Coulomb, Total Power In/Out, Cells | Base State, Voltage State, Current State, Temperature State, Barcode, Device Type, Firm Version, Coulomb State, Battery State, CMOS Status, DMOS Status, BAT/PWR Protect ENA, Battery Events, Power Events, System Fault |

## Notes

- **Check the unit of the currents once.** The header of the generated file says mA, as the component delivered them when the file was written; the current
  component README says A. Compare *Current* with the display of the battery before you build automations on it.
- **Texts are mapped.** `Dischg` is shown as `Discharge`, and the *Battery State* codes `0x00`, `0x01`, `0x02` and `0x04` as normal, maintenance, Low Battery and End of Life.
- **Texts come from `i18n/en.yaml`** (`txt_pytes_*`). Add a language file the usual way, see [Conventions](../CONVENTIONS.md#languages).
- **On an ESP32-S** (Xtensa) the linker fails with 13 or more batteries; the component README names the build flag that fixes it.

---

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)
