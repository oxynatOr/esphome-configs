# Power monitoring

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)

Energy meters from `hardware/power-monitoring/` and the runtime calibration of the BL0942. The meters share the ids `bvoltage`, `bcurrent`, `bpower`
(and `benergy`, `bfreq` where the chip has them), so the plug logic, the energy counters and the calibration work with any of them.

> [!NOTE]
> Not confirmed with the files of this repository yet. The calibration was ported from an older config of the owner and is being tested again together with the devices.
> Everything below is read from the files, not measured. `python scripts/check.py --esphome` passes for the projects that use them.

| Meter | File | Interface | Entities | Calibration |
| --- | --- | --- | --- | --- |
| BL0942 | `bl0942.yaml` | UART, 9600 baud | voltage, current, power, energy, frequency | at runtime, see [below](#bl0942-runtime-calibration) |
| HLW8012 / BL0937 | `hlw8012.yaml` | 3 GPIO (SEL, CF, CF1) | voltage, current, power | substitutions, see [below](#hlw8012-and-bl0937) |
| CSE7766 | `cse7766.yaml` | UART, 4800 baud, even parity | voltage, current, power, energy | none, see [below](#cse7766) |
| PZEM-004T | `pzem-ac.yaml` | Modbus | current, voltage, energy, power, frequency, power factor | none |
| Energy counters | `energy-counters.yaml` | from `bpower` | Energy Today, Energy Total in kWh | not needed |

The files live in `hardware/power-monitoring/`. Texts come from `i18n/en.yaml` (`txt_bl0942_*`, `txt_cal_*`, `txt_hlw8012_*`, `txt_energy_*`, ...).

## BL0942 runtime calibration

`bl0942-calibration.yaml` lets you correct the BL0942 without reflashing. The four reference numbers of the component (voltage, current, power, energy) become
entities, and buttons compute a new reference from a reading of a reference meter.

### Files

| File | Purpose |
| --- | --- |
| `hardware/power-monitoring/bl0942.yaml` | The meter: UART (pins `bl0942_tx_pin` / `bl0942_rx_pin`), update interval `bl0942_update_interval` (1 s), the four default references |
| `hardware/power-monitoring/bl0942-calibration.yaml` | Reference numbers, target numbers, calibrate buttons, reset button and two Home Assistant actions |
| `hardware/power-monitoring/energy-counters.yaml` | Optional: Energy Today and Energy Total from `bpower` (needs a `time:` platform) |

The Plug S, Plug M and every other project that includes the calibration package already have it. The PM Mini project does not include it; add it as below.

### ESPHome config

```yaml
packages:
  i18n: !include esphome-configs/i18n/en.yaml
  bl0942: !include esphome-configs/hardware/power-monitoring/bl0942.yaml
  calibration: !include esphome-configs/hardware/power-monitoring/bl0942-calibration.yaml
```

The calibration needs the ids `bl0942_1`, `bvoltage`, `bcurrent`, `bpower` and `benergy` from `bl0942.yaml`. It also defines the `api:` block with its two actions.

### How it works

The `*_reference` values are plain divisors on the ESPHome side (`value = raw / reference`). A calibration scales the old reference by how far the display is off:

```text
new reference = old reference * (displayed value / reference meter value)
```

The new reference is applied at once and stored in flash (`restore_value`). After a reboot the stored numbers are handed to the component again, before the first UART packet.
The default references are the ESPHome values `15883.34116`, `251065.6814`, `623.0270705` and `5347.484240`; they only apply when no stored value exists.

### Calibrate a unit

> [!WARNING]
> You work on mains voltage. Use a reference meter that is rated for it and a load you know (a resistive load such as a heater or a lamp gives the most stable value).
> Do not open the device while it is plugged in.

1. **Connect** the load and the reference meter and let the readings settle.
2. **Enter the value** of the reference meter in the target number (*Cal Target Voltage* in V, *Cal Target Current* in A, *Cal Target Power* in W).
3. **Press** *Calibrate Voltage*, *Calibrate Current* or *Calibrate Power*. The log shows one line per channel, for example `voltage: shown 241.300 vs measured 239.000 (+0.96%) -> ref 15883.341 => 16036.193`.
4. **Check** the displayed value against the reference meter. Repeat with a second load for current and power if you want to see the spread.
5. **Keep the numbers.** The log lines show the new references. Write them into your own device config as `bl0942_voltage_reference`, `bl0942_current_reference`
   and `bl0942_power_reference`, so they survive an erased flash and a re-adoption.

*Reset Calibration* sets the four references back to the values from the YAML.

### Entities

| Entity | Kind | Notes |
| --- | --- | --- |
| *Cal Voltage Reference*, *Cal Current Reference*, *Cal Power Reference*, *Cal Energy Reference* | number (config), stored in flash | Ranges 1000 to 50000, 10000 to 1000000, 100 to 20000 and 100 to 100000. Editing one applies it at once. |
| *Cal Target Voltage*, *Cal Target Current*, *Cal Target Power* | number (config), not stored | Defaults 239 V, 0 A, 0 W. A target of 0 or less aborts the calibration (`measured value must be > 0`). |
| *Cal Max Deviation* | number (config), stored | Default 60 %, range 1 to 90. A reading further off than this aborts the calibration, so a typo does not ruin the reference. |
| *Calibrate Voltage*, *Calibrate Current*, *Calibrate Power* | button (config) | Run the calculation above for one channel. |
| *Reset Calibration* | button (config) | References back to the YAML values. |

### Home Assistant actions

The same calculation can be called from a script or the developer tools. This is also the only way to calibrate the energy channel, which has no button:

```yaml
action: esphome.<device>_calibrate
data:
  channel: voltage    # voltage, current, power or energy
  measured: 229.7     # value of the reference meter, in the unit of the displayed sensor
```

`esphome.<device>_apply_references` hands the stored numbers to the component again.

### Notes

- **Presses are rejected, not clamped.** Without a valid reading (`no valid reading`) or beyond *Cal Max Deviation* the log says `Aborted: ...` and nothing changes.
- **Flash writes are delayed.** Stored numbers are written with the interval of `core/preferences.yaml` (`preferences_flash_write_interval`, 60 s by default).
  Wait that long after a calibration before you cut the power.
- **The energy reference** is a plain number and has no target entity. Change it with the *Cal Energy Reference* number or the `calibrate` action with `channel: energy`.

## HLW8012 and BL0937

`hlw8012.yaml` (NOUS A1T, Gosund SP1) measures with the HLW8012 or BL0937 on three GPIOs. There is no runtime calibration; the correction lives in substitutions:

| Substitution | Default | Meaning |
| --- | --- | --- |
| `hlw8012_sel_pin` / `hlw8012_cf_pin` / `hlw8012_cf1_pin` | `GPIO12` / `GPIO4` / `GPIO5` | Pins of the chip |
| `hlw8012_change_mode_every` | `4` | Readings between switching voltage and current |
| `hlw8012_current_resistor` | `0.001` | Shunt in ohm (ESPHome example value, calibrate it) |
| `hlw8012_voltage_divider` | `2351` | Divider ratio (ESPHome example value, calibrate it) |
| `hlw8012_update_interval` | `10s` | Update interval |

Compare the readings with a reference meter and adjust `hlw8012_current_resistor` and `hlw8012_voltage_divider` in your own device config. The Gosund SP1 file ships
`0.00221` and `871`, taken from devices.esphome.io, see [Plugs and meters](plugs.md#gosund-sp1).

## CSE7766

`cse7766.yaml` reads the CSE7766 over the UART (4800 baud, even parity) on `cse7766_rx_pin` (default `GPIO3`). The readings are uncalibrated.

## PZEM-004T

`pzem-ac.yaml` needs a `modbus:` component on a UART; `examples/power-pzem-ac.yaml` shows the wiring in YAML. Substitutions: `pzem_address` (1) and `pzem_update_interval` (10 s).

## Energy counters

`energy-counters.yaml` integrates `bpower` into *Energy Today* (resets daily, needs a `time:` platform) and *Energy Total*, both in kWh and restored after a reboot.

---

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)
