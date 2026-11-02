# Sensors

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)

Environment and temperature sensors from `hardware/sensors/`. Each file is a package that you include once (or once per sensor, where noted) and that brings its own
entities, with texts from `i18n/en.yaml`. The I2C bus is not part of the sensor files: include `core/i2c.yaml` once, or define `i2c:` yourself.

> [!NOTE]
> Not confirmed with the files of this repository yet. The sensors were ported from older configs of the owner and are being tested again.
> Everything below is read from the files, not measured. `python scripts/check.py --esphome` passes for `examples/sensors-*.yaml`.

| Sensor | File | Bus | Entities | Instances |
| --- | --- | --- | --- | --- |
| BME280 | `bme280.yaml` | I2C | temperature, pressure, humidity, absolute humidity, dew point | one |
| BMP280 | `bmp280.yaml` | I2C | temperature, pressure | one |
| BME680 | `bme680.yaml` | I2C | temperature, humidity, pressure, gas resistance, dew point, absolute humidity, air quality, gas baseline | several, each a sub-device |
| BME680 / BME688 with BSEC2 | `bme68x-bsec2.yaml` | I2C, ESP32 | IAQ, CO2 and VOC equivalent, classifications, temperature, humidity, pressure, dew point | one |
| DS18B20 | `ds18b20.yaml` with `one-wire-hub.yaml` | 1-Wire | temperature | several |
| NTC | `ntc-temperature.yaml` | ADC | temperature | one |

## Before you start

- [ ] this repository is cloned into your ESPHome folder as `esphome-configs/` (see the [README](../README.md#use-it-from-your-own-esphome-folder))
- [ ] for I2C sensors: `esphome-configs/core/i2c.yaml` in your packages (bus id `i2c_bus`, `GPIO21` / `GPIO22`, 100 kHz, scan at boot) or your own `i2c:` block with that id
- [ ] a board from `hardware/boards/` or your own `esp32:` / `esp8266:` block

## BME280

Temperature, pressure and humidity, plus absolute humidity and dew point calculated from them.

```yaml
packages:
  i2c: !include esphome-configs/core/i2c.yaml
  board: !include esphome-configs/hardware/boards/esp32.yaml
  i18n: !include esphome-configs/i18n/en.yaml
  bme280: !include esphome-configs/hardware/sensors/bme280.yaml
```

| Substitution | Default | Meaning |
| --- | --- | --- |
| `bme280_address` | `0x76` | I2C address |
| `bme280_update_interval` | `60s` | Update interval |
| `bme280_temperature_oversampling`, `bme280_pressure_oversampling`, `bme280_humidity_oversampling` | `16x` | Oversampling per value |
| `bme280_iir_filter` | `"OFF"` | `OFF`, `2X`, `4X`, `8X` or `16X` |

## BMP280

Temperature and pressure, same options as the BME280 without humidity (`bmp280_address` `0x76`, `bmp280_update_interval` `60s`, `bmp280_iir_filter`,
`bmp280_temperature_oversampling`, `bmp280_pressure_oversampling`).

```yaml
packages:
  i2c: !include esphome-configs/core/i2c.yaml
  board: !include esphome-configs/hardware/boards/esp32.yaml
  i18n: !include esphome-configs/i18n/en.yaml
  bmp280: !include esphome-configs/hardware/sensors/bmp280.yaml
```

## BME680

One sensor, one sub-device in Home Assistant (*Air sensor 1*, ids `bme680_1_*`). Include the file once per sensor with `vars:`; several sensors can share a bus or sit on
different buses. The file does not define the bus, so that sensors can share it.

```yaml
i2c:
  - id: bus_a
    sda: GPIO21
    scl: GPIO22
  - id: bus_b
    sda: GPIO16
    scl: GPIO17

packages:
  board: !include esphome-configs/hardware/boards/esp32.yaml
  i18n: !include esphome-configs/i18n/en.yaml
  room_1: !include
    file: esphome-configs/hardware/sensors/bme680.yaml
    vars:
      bme680_id: "1"
      bme680_name: Server room
      bme680_i2c_id: bus_a
  room_2: !include
    file: esphome-configs/hardware/sensors/bme680.yaml
    vars:
      bme680_id: "2"
      bme680_name: Workshop
      bme680_i2c_id: bus_b
      bme680_address: "0x76"
```

| Substitution | Default | Meaning |
| --- | --- | --- |
| `bme680_id` / `bme680_name` | `1` / `Air sensor` | Sub-device *Air sensor 1* and the ids; one value per sensor |
| `bme680_i2c_id` | `i2c_bus` | Id of the `i2c:` bus |
| `bme680_address` | `"0x77"` | `0x76` with SDO to GND |
| `bme680_update_interval` | `60s` | Update interval |
| `bme680_iir_filter` | `3x` | IIR filter |
| `bme680_oversampling_temp`, `bme680_oversampling_hum`, `bme680_oversampling_press` | `16x` | Oversampling |
| `bme680_heater_temperature` / `bme680_heater_duration` | `320` / `150ms` | Gas heater in °C (200 to 400) and duration |
| `bme680_temp_offset` | `-1.5` | Offset for self-heating, in °C |
| `bme680_hum_offset` / `bme680_press_offset` | `0.0` | Offsets |

### Air quality

*Air Quality* is a heuristic in percent, **not** the Bosch IAQ: 75 % of the score is the gas resistance against a baseline, 25 % is humidity.

- **Baseline:** a memory of the best (highest) gas resistance. It follows a rise by 5 % of the difference per update and a fall by only 0.05 %, so it adapts slowly
  to a polluted room. It is stored in flash and shown as the diagnostic entity *Gas Baseline*.
- **Humidity:** best at 40 % relative humidity, falling linearly to 0 at 0 % and 80 %.
- **First hours:** the baseline needs time to settle; read the value as a trend, not as an absolute number.

## BME680 / BME688 with BSEC2

Uses the BSEC2 library for the Bosch IAQ. One instance per device, ESP32 only (BSEC2 needs a lot of flash and RAM). Do not combine it with `bme680.yaml` on the same sensor.

```yaml
packages:
  i2c: !include esphome-configs/core/i2c.yaml
  board: !include esphome-configs/hardware/boards/esp32.yaml
  i18n: !include esphome-configs/i18n/en.yaml
  bme68x_bsec2: !include esphome-configs/hardware/sensors/bme68x-bsec2.yaml
```

| Substitution | Default | Meaning |
| --- | --- | --- |
| `bme68x_model` | `BME688` | `BME680` or `BME688` |
| `bme68x_address` | `0x77` | I2C address |
| `bme68x_i2c_id` / `bme68x_bsec2_id` | `i2c_bus` / `bme68x_bsec2_hub` | Ids of the bus and the hub |
| `bme68x_sample_rate` and `bme68x_sample_rate_temperature` / `_humidity` / `_pressure` | `LP` | Sample rates |
| `bme68x_algorithm_output` | `classification` | BSEC2 algorithm output |
| `bme68x_op_age` | `4d` | Operating age |
| `bme68x_save_interval` | `6hours` | How often the BSEC2 state is saved to flash |
| `bme68x_vcc_voltage` | `3.3V` | Supply voltage |
| `bme68x_temperature_offset` | `0` | Offset for self-heating |
| `bme68x_altitude` | `0` | Height in m for *Absolute Pressure* |

Besides the measured values the file adds *Dew Point*, *Absolute Humidity* and *Absolute Pressure* (`pressure + altitude / 8`, a rough value of about 1 hPa per 8 m),
and two text sensors: *IAQ Classification* (Excellent up to 50, Good to 100, Lightly polluted to 150, Moderately polluted to 200, Heavily polluted to 250,
Severely polluted to 350, Extremely polluted above) and *CO2 Classification* (Excellent to 400 ppm, Normal to 1000, Unhealthy to 2000, Health Risk to 5000, DANGER! above).
The classification texts are English literals and are not translated.

> [!NOTE]
> *IAQ Accuracy* tells you how far BSEC2 has calibrated itself. Right after a start or after the state is lost, the IAQ values are not reliable.

## DS18B20

One DS18B20 per file instance on a 1-Wire bus. The hub file defines the bus; the sensor file is included once per sensor, and **the address of every sensor must be set**:
the default `0x0000000000000000` is a placeholder. The device log lists the addresses of the sensors it finds.

```yaml
packages:
  board: !include esphome-configs/hardware/boards/esp32.yaml
  i18n: !include esphome-configs/i18n/en.yaml
  one_wire_hub: !include esphome-configs/hardware/sensors/one-wire-hub.yaml
  water_in: !include
    file: esphome-configs/hardware/sensors/ds18b20.yaml
    vars:
      ds18b20_id: water_in
      ds18b20_name: Water in
      ds18b20_address: "0x1234567890abcdef"
  water_out: !include
    file: esphome-configs/hardware/sensors/ds18b20.yaml
    vars:
      ds18b20_id: water_out
      ds18b20_name: Water out
      ds18b20_address: "0xfedcba0987654321"
```

The two addresses above are placeholders.

| Substitution | Default | Meaning |
| --- | --- | --- |
| `one_wire_pin` / `one_wire_id` | `GPIO4` / `one_wire_hub` | Data pin (with a 4.7 kΩ pull-up to 3.3 V) and bus id |
| `ds18b20_one_wire_id` | `one_wire_hub` | Bus id; must match `one_wire_id` |
| `ds18b20_address` | `"0x0000000000000000"` | 64 bit address, **always override** |
| `ds18b20_id` / `ds18b20_name` | `ds18b20_temperature` / *Temperature* | Override both when you use several sensors |
| `ds18b20_resolution` | `12` | 9 to 12 bit |
| `ds18b20_update_interval` | `60s` | Update interval |

## NTC

A temperature sensor on an ADC pin with a 10 kΩ resistor. The plug and meter revisions use it for the over-temperature protection and set the pin and the B constant
themselves; you only include it yourself on a new board. It creates the ids `ntc_temp`, `temp_resistance_reading` and `temp_analog_reading`.

| Revision | Pin | B constant |
| --- | --- | --- |
| Plug M Gen3 | `GPIO1` | `3950` |
| Plug S Gen3, PM Mini Gen3 | `GPIO3` | `3350` |

| Substitution | Default | Meaning |
| --- | --- | --- |
| `ntc_pin` | `GPIO1` | ADC pin |
| `ntc_b_constant` | `"3950"` | B constant of the NTC |
| `ntc_attenuation` | `12db` | ADC attenuation (ESP32) |
| `ntc_update_interval` | `1s` | Update interval |

---

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)
