# Changelog

All notable changes are listed here, newest first. Versions follow SemVer (`MAJOR.MINOR.PATCH`), tags look like `v1.2.3`.
New entries go under `## [Unreleased]`; `scripts/release.py` moves them under the new version. Breaking changes are marked **Breaking**.

## [Unreleased]

### Added
- Pytes E-Box: 8 more entities per battery that the component offers (MOS temperature, power, min/max/delta cell voltage, device time, balance voltage and temperature state). The module has 167 entities per battery now. New `examples/pytes-e-box.yaml` (two batteries, ESP32-C3) so `check.py --esphome` validates the module.
- `scripts/versions.py` lists every version number of the repository and the neighbouring repositories.
- Devices moved here from the example configs of free-shelly-ota: Shelly Power Strip 4 Gen4 (`projects/power-strip/rev4.yaml`, hardware in `hardware/plugs/power-strip/`),
  Shelly Multicolor Bulb E27 Gen3 (`projects/multicolor-bulb/rev3.yaml`, hardware in `hardware/lights/multicolor-bulb/`, KP18068 driver and `rgbw_ct_table` light from
  `oxynatOr/esphome-kp18058`, pinned commit) and Shelly Duo Bulb E27 Gen3 (`projects/duo-bulb/rev3.yaml`, hardware in `hardware/lights/duo-bulb/`). Each has an optional
  `ota-stock-layout.yaml` for the install over OTA from the stock firmware (needs the stock CSV from `ota.py partition-csv`).
- New function folder `hardware/lights/`: the light effects as packages (`effects/`: daylight by time and by sun, night by time and by sun, scenes, sunrise alarm),
  and for the Multicolor Bulb over-temperature protection and a dim range. `examples/multicolor-bulb-full.yaml` includes all of them.
- Texts for these devices in `i18n/en.yaml` (`txt_strip_*`, `txt_light_*`, effect names included). No German overrides yet.
- Documents `docs/power-strip-rev4.md`, `docs/multicolor-bulb-rev3.md` and `docs/duo-bulb-rev3.md` (pins, status, what is untested).
- `docs/plug-s-rev3.md` (ported Plug S documentation), `hardware/sensors/bmp280.yaml`, IIR filter and oversampling options for the BME280.

- Adoptable `-full` projects: `projects/multicolor-bulb/rev3-full.yaml` (scenes, daylight and night by time, sunrise alarm, over-temperature protection, dim range), `projects/plug-m/rev3-full.yaml` and `projects/plug-s/rev3-full.yaml` (the failsafe add-on). They include the plain `rev3.yaml` and have their own `project.name`, so they are separate devices in the dashboard; the sun based effects stay optional because they need coordinates.
- `examples/multicolor-bulb-effects-test.yaml`: every Multicolor Bulb effect with short periods, to try them within minutes.

### Changed
- Documentation: new function pages `docs/power-monitoring.md` (meters and the BL0942 runtime calibration), `docs/controllers.md` (PID fan, autotune), `docs/batteries.md`
  (Pytes E-Box) and `docs/sensors.md` (BME280, BMP280, BME680, BSEC2, DS18B20, NTC). Not breaking: text only.
- Documentation: `docs/plugs.md` describes the Plug M, PM Mini, NOUS A1T, Gosund SP1 and the Meross-style plug (one page per device class, own pages only for large devices),
  `templates/device-page.md` is the starting point for a page, the README lists all nine projects, and `scripts/check.py` fails when a project is named in no page of `docs/`.
  The catalog shows the page of every project. Not breaking: text and checks only.
- Documentation: the README (English and German) shows the adoption stub with its release tag, the clone form, the long remote form with `vars:` and the language
  packages with relative includes. The device pages of the Power Strip, Multicolor Bulb and Duo Bulb have an `ESPHome config` block and link to the free-shelly-ota device
  pages for the OTA commands instead of copying them. All pages follow one Markdown style (CONVENTIONS.md, Documents), checked by `scripts/check.py`. Not breaking: text only.
- Texts that were literal in lambdas and notifications are `txt_*` keys now, with German overrides: IAQ and CO2 classes (BSEC2), PID status and autotune status,
  plug notifications (over-current, over-power, over-temperature, sensor fault, auto-off, standby), "Last Fault" and the Pytes state maps. The English texts are unchanged;
  a notification that carried a limit now reads `<text> <limit> <unit>`. `txt_restart` was never used and is removed. Not breaking: English output is identical.
- **Breaking:** hardware revision files are named `rev<N>.yaml` instead of `v<N>.yaml` (`projects/plug-m/rev3.yaml`, `hardware/plugs/plug-m/rev3.yaml`, ...), so they cannot be
  mistaken for releases. `esphome.name` and `esphome.project.name` change accordingly (`ioxys.plug-m-rev3`); a device adopted before has to be adopted again.
- Versioning: one number for the repository. New `VERSION` and `.esphome-version`; `scripts/release.py` (replaces `bump-tag.py`) is the only thing that writes version
  numbers, `scripts/check.py` fails when `VERSION`, `project.version`, the tag in `package_import_url`, `min_version` and the changelog disagree, and
  `.github/workflows/release.yaml` checks a pushed tag and publishes the GitHub release. Every project now has `esphome.min_version`. See CONVENTIONS.md, Versioning.
- **Breaking** for anyone who includes single files from outside the repository: files of the repository include each other with relative `!include` paths instead of
  `github://...@tag`. One tag now covers the whole tree and a local clone works without pushing. Only `package_import_url` keeps the `github://` form.
  Stubs adopted at `v0.1.0` keep working because they pin that tag.
- `check.py` rejects `github://` references to this repository and include targets that do not exist; its ESPHome validation no longer needs to rewrite references.

### Fixed
- `hardware/power-monitoring/cse7766.yaml` and `docs/plugs.md`: the calibration hint named `!extend`, which cannot reach the sub-sensors of the CSE7766; it names a `platform: copy` sensor with `calibrate_linear` now (tried with `esphome config`).
- `hardware/plugs/plug-m/ota-stock-layout.yaml`: together with the project it failed with "ID ota_esphome redefined" (a second `platform: esphome` entry does not merge
  with the one of `core/ota.yaml`). It extends that entry now (`- id: !extend ota_esphome`) and only adds `allow_partition_access: true`, as the stock layouts of the
  Power Strip and the bulbs do.

## [0.1.0] - 2026-10-12

### Added
- Core packages: api, ota, safe mode, logger, preferences, SNTP and Home Assistant time, WiFi (DHCP, static), I2C, UART.
- Diagnostics: uptime and version, WiFi, ESP32 (heap, chip temperature), Pico, debug (with and without PSRAM).
- Sensors: BME280, BME680 (multi-instance, own sub-device), BME680/BME688 with BSEC2, DS18B20 on a 1-Wire hub, NTC.
- Power monitoring: BL0942 (with runtime calibration), HLW8012/BL0937, CSE7766, PZEM-004T, energy counters.
- Controllers: PID fan/heater (own sub-device) with PWM outputs for ESP32 and RP2040, and an autotune package.
- Batteries: Pytes E-Box (generated, own sub-device per battery).
- Devices: Shelly Plug M Gen3 and Plug S Gen3 (protection, status LED, add-ons), Shelly PM Mini Gen3,
  NOUS A1T, Gosund SP1, Meross-style CSE7766 plug.
- UI: colour palettes.
- Languages: English reference and German overrides.
- Tooling: `scripts/check.py`, `scripts/bump-tag.py` (now `scripts/release.py`), `scripts/gen-catalog.py` and templates.
