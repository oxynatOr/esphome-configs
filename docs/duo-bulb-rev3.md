# Shelly Duo Bulb E27 Gen3

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)

Packages for the **Shelly Duo Bulb E27 Gen3** (S3BL-D010009AEU, ESP32-C3, 8 MB flash, warm and cold white LEDs on two PWM pins).
Moved here from the example configs of [free-shelly-ota](https://github.com/oxynatOr/free-shelly-ota), which installs ESPHome over the network.

> [!NOTE]
> The owner flashed ESPHome over UART and it runs. The OTA route from the stock firmware (profile `DuoBulbG3`) was not run on this bulb yet.
> This version passes `python scripts/check.py --esphome`; the light itself was not measured.

## Before you start

- [ ] this repository is cloned into your ESPHome folder as `esphome-configs/` (see the [README](../README.md#use-it-from-your-own-esphome-folder)), or the bulb is adopted from `projects/duo-bulb/rev3.yaml`
- [ ] `secrets.yaml` has `wifi_ssid` and `wifi_password`
- [ ] for the install from the stock firmware: UART or USB access as your way back

## Files

| File | Purpose |
| --- | --- |
| `projects/duo-bulb/rev3.yaml` | Adoptable device: ties the packages below together |
| `hardware/lights/duo-bulb/rev3.yaml` | Hardware: board, two LEDC outputs, `cwww` light |
| `hardware/lights/duo-bulb/ota-stock-layout.yaml` | Optional: Shelly's partition table, so the firmware can be installed over OTA from the stock firmware |

## ESPHome config

```yaml
packages:
  bulb: !include esphome-configs/projects/duo-bulb/rev3.yaml
```

## Pins and values

| Function | Value | Source |
| --- | --- | --- |
| Warm white | GPIO4 (LEDC channel 0), not inverted | stock 2.0.1 firmware, static analysis |
| Cold white | GPIO5 (LEDC channel 1), not inverted | stock 2.0.1 firmware, static analysis |
| PWM | 1 kHz, 11 bit | stock firmware (LEDC timer arguments) |
| Colour temperature range | 2700 K to 6500 K | stock firmware |

None of it was measured on the bulb. If full brightness is dark, add `inverted: true` to the pins.

## Flash it

Installing over the network from the stock firmware is done with free-shelly-ota. Its
[DuoBulbG3 device page](https://github.com/oxynatOr/free-shelly-ota/blob/main/docs/devices/DuoBulbG3.md) has the commands, the log lines to look for
and the way back. This repository adds one thing: the partition table of the stock firmware.

1. **Get the table** `DuoBulbG3-stock.csv` next to your YAML (the device page says where it comes from).
2. **Add the layout** as a package after the project:

   ```yaml
   packages:
     bulb: !include esphome-configs/projects/duo-bulb/rev3.yaml
     ota_layout: !include esphome-configs/hardware/lights/duo-bulb/ota-stock-layout.yaml
   ```

3. **Compile and send** as described on the device page.

---

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)
