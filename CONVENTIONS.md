# Conventions

[← README](README.md) · [Catalog](docs/CATALOG.md) · [Changelog](CHANGELOG.md)

Single source of truth for this repository. `scripts/check.py` enforces everything that can be checked
mechanically; whatever it cannot catch is checked in review.

## Where does a new file go?
1. Works on any device, only with different values (ids, pins, reference values)? -> `hardware/<function>/`,
   parametrised via `substitutions:`.
2. Contains GPIOs or IC variants of one specific model? -> `hardware/<family>/<model>/<revision>.yaml`.
3. A complete, adoptable device? -> `projects/<family>/<revision>.yaml` with `dashboard_import`. Thin: only `packages:`.
4. Infrastructure shared by all devices (api, ota, wifi, time, i2c)? -> `core/`.
5. Visible texts? -> `i18n/en.yaml` (all keys) and optionally `i18n/de.yaml` (overrides).
6. Real calibration values, personal entity ids or credentials of one device -> never here, keep them in the private repo.

Function folders in `hardware/`: `boards`, `sensors`, `diagnostics`, `power-monitoring`, `controllers`, `batteries`,
`meters`, `plugs` (`common`, `addons`, `<model>/<revision>`; the Power Strip lives here too), `lights` (`effects`, `<model>/<revision>`), `ui-elements`.
Use `python scripts/gen-catalog.py` output (`docs/CATALOG.md`) to see what already exists before adding a new file.

## Variants
| Axis | Example | Location |
| --- | --- | --- |
| Chip | ESP32, ESP8266, RP2040 | `hardware/boards/<chip>.yaml` |
| Hardware revision | rev2, rev3 (the hardware generation, not a release) | `hardware/<family>/<model>/revN.yaml` (includes its board) |
| Release of this repository | 0.2.0, 0.2.1 | git tag `vX.Y.Z` plus `VERSION`, never folders (see Versioning) |

## Naming
- Files and directories: `kebab-case`. `.yaml` extension only.
- `id:` values and substitution names: `snake_case`, substitutions prefixed with their module (`wifi_static_ip`).
- User-visible texts: substitutions `txt_<module>_<name>`, defined in `i18n/`.
- `esphome.project.name`: `ioxys.<kebab-name>-rev<N>`, one per adoptable file.
- Contract ids that a device family shares (plugs): `relay`, `bvoltage`, `bcurrent`, `bpower`, `benergy`, `ntc_temp`,
  `temp_analog_reading`, `rgb_lights`, `fault_lock`. Lights: the light is `bulb`, the time is `homeassistant_time` (core/time-homeassistant.yaml), the sun
  is `ha_sun` (lights/effects/daylight-sun.yaml). Modules rely on them; do not rename.

- Revision files are named `rev<N>.yaml` (never `vN`, which looks like a release); `check.py` enforces it.

## File layout
- Every file starts with the header block (within the first 15 lines):
  `# Purpose:`, `# Requires:`, `# Chip:`, `# Substitutions:` (list them with defaults, or `none`).
- 2 spaces indentation, comments in English, lists indented under their key.
- Defaults for substitutions are documentation values, never real ones.

## Multi-instance modules and sub-devices
- A module that is included several times (batteries, fans, BME680 sensors) creates its **own sub-device** and sets
  `device_id` on every entity. Device and entity ids contain the instance variable:
  ```yaml
  esphome:
    devices:
      - id: battery_${pytes_battery_num}
        name: "${pytes_battery_prefix} ${pytes_battery_num}"
  ```
- Entity names inside such a module are short (`Voltage`, `Cell 3 Voltage`); the sub-device carries the context.
- Single-instance hardware (BL0942, NTC, relay, diagnostics) attaches to the main device, no `device_id`.
- Instances are included with `vars:`: `!include` with `file:` + `vars:` locally, and for a module taken from the remote
  repository the long form `url:` / `ref:` / `files: - path: ... vars:`. The `github://` shorthand cannot take vars.
- A device that several modules share (CT clamps) is created once by the device config; modules take its id as a substitution.

## Hooks into other components
- `!extend` only reaches top-level entities with an id. To hook into a sub-sensor (for example `current` of the BL0942)
  use a `platform: copy` sensor with `internal: true` and put `on_value` / `on_value_range` there.
- An `ota:` entry that other packages extend has `id: ota_esphome`; they use `- id: !extend ota_esphome`.

## Secrets and personal data
- Only `!secret wifi_ssid`, `wifi_password` and `wifi_ap_password` are allowed.
- No real IPs (use 192.0.2.x, 198.51.100.x, 203.0.113.x), MACs, keys, names or passwords.

## References between files
- Files of this repository include each other with **relative** `!include` paths
  (`packages: protection: !include ../../hardware/plugs/common/relay-protection.yaml`), never with `github://`.
  ESPHome resolves them inside a remote package as well (tested with 2026.9.1), so one tag gives the whole tree and a
  local clone works without pushing. `check.py` rejects `github://` references to this repository and include targets that do not exist.
- The only `github://` reference is `dashboard_import.package_import_url` of a project; it carries the release tag
  and points to the file itself. `scripts/release.py` changes all of them together, never `@main`.
- `import_full_config` stays `false`: a copied project file would lose its relative includes.
- Using a module outside the repository (your own device config): include it from a local clone
  (`!include esphome-configs/hardware/...`) or via the long remote form with `url:` / `ref:` / `files:`.
- Remote packages cannot ship local files (images, C++ headers, partition tables). Such things stay in the private repo
  or become an external component.

## Languages
- `en.yaml` has every key, other languages only override. Keys unknown to `en.yaml` are errors.
- Included as packages (`i18n_base` first, language after); never via `!include` of a single block.
- Effect names that code compares as strings (`"Live Current"`) stay literal.
- Texts inside lambdas and notifications are keys too: `return {"${txt_pid_fan_status_idle}"};`. A number goes behind the key, not into it
  (`"${txt_plug_notify_off_current} ${plug_max_current} A"`), so every language keeps the value.

## Documents
Same style as the neighbouring project free-shelly-ota. `scripts/check.py` enforces the mechanical part for `*.md` in the root and in `docs/`.
- English, plain and short: say what to do, then why. `README.de.md` is the German twin. No marketing words.
- No em dashes, curly quotes or arrows in prose (`←` only in the link row). Dates as `2026-10-23`. Commands, flags, file names, keys and
  hex values in backticks. Placeholders in angle brackets (`<device IP>`), never a real IP, MAC, SSID or key.
- Page order: `# Title` (sentence case), the link row (`[← README](../README.md) · [Catalog](CATALOG.md)`), one intro paragraph, `##` sections, `---` and the link row again.
  Device pages use, where they apply: Before you start, Files, ESPHome config, Pins, Flash it, Notes for this device. Extra sections follow.
- Lists start with `-`, a fact with a lead-in: `- **Wipes settings.** Rest of the sentence.` Checks are task lists (`- [ ] ...`).
  Tables use `| --- |` and short cells. Numbered steps start with a bold verb, a code block under a step is indented by 3 spaces.
- One page per class, not per device: the class is the function folder under `hardware/` (`docs/plugs.md`, `power-monitoring.md`, `controllers.md`,
  `batteries.md`, `sensors.md`). A small device is a `##` section of it with the same headings as a device page, one level deeper. A device that needs
  about 100 lines or more (own add-ons, own OTA route) gets its own page `docs/<name>-rev<N>.md`. Start from `templates/device-page.md`.
- Every project in `projects/` is named (by its path) in a page of `docs/`; `check.py` fails otherwise.
- Notes are GitHub alerts, one idea each: `> [!NOTE]` for the test status of a device, `> [!IMPORTANT]`, `> [!TIP]`, `> [!WARNING]`.
- Say how you know it. What was read from firmware and not measured is "not confirmed"; say what was not checked.
- Commands of other projects (for example `ota.py` of free-shelly-ota) are not copied here; link to their device page instead.
- Code blocks with YAML have the language tag and are tried with `esphome config` before they are committed.
- The catalog `docs/CATALOG.md` is generated; change `scripts/gen-catalog.py`, not the file.

## Validation
- `python scripts/check.py` - conventions (fast, run it after every change).
- `python scripts/check.py --esphome` - additionally `esphome config` for every file in `projects/` and `examples/`
  (needs `esphome` and a `secrets.yaml` copied from `secrets.example.yaml`).
- A compile (`esphome compile`) is the only test of C++ lambdas; do it for one project per release.
  On Windows run it from PowerShell (the ESP-IDF installer refuses Git Bash/MSys), clear `IDF_PATH` / `IDF_TOOLS_PATH`
  if they point to a missing install, and keep `PLATFORMIO_CORE_DIR` short (the RP2040 toolchain clone fails on long paths).
- New module = new example in `examples/` (two instances for multi-instance modules).

## Versioning
**One number for the whole repository.** `VERSION` holds the last released version; the tag `vX.Y.Z`, `esphome.project.version`
of every project, the tag in every `package_import_url` and the newest `CHANGELOG.md` heading carry exactly that number.
`python scripts/check.py` fails if one of them differs, and CI refuses a tag that does not match.

- **Format:** `MAJOR.MINOR.PATCH`, three numbers (no fourth part, no leading `v` in files). `0.0.0` is only the placeholder in
  `templates/` and `examples/`, never a release.
- **Only `scripts/release.py` writes version numbers**, in a release commit of its own. Feature branches and PRs never touch
  `VERSION`, `project.version`, the tag in a URL or a changelog heading; they only add lines under `## [Unreleased]`.
- **Which number rises** (below 1.0.0 a breaking change also raises MINOR):

  | Change | Examples | Bump |
  |---|---|---|
  | Bug fix, same interface | wrong filter, typo in code, docs | PATCH: 0.5.4 -> 0.5.5 |
  | New module, device, project, entity, or an optional substitution with a default | BMP280, Multicolor Bulb | MINOR: 0.5.4 -> 0.6.0 |
  | Break: renamed or removed substitution, id or `txt_` key, changed default behaviour, moved file, changed `project.name` | relative includes, `revN` files renamed | MINOR below 1.0.0, MAJOR from 1.0.0 |

  Example: everything is at 0.5.4, a sensor template gets fixed -> release 0.5.5. All projects then show 0.5.5, also those that do not
  use the sensor; `python scripts/release.py --affected` lists which projects really changed.
- **Releasing:** `python scripts/release.py X.Y.Z` (dry run), `... --apply --git` (writes the numbers, `check.py`, release commit and
  annotated tag). It only works on a clean `main` that is not behind `origin/main`, never pushes, and prints the push commands.
  Pushing the tag starts `.github/workflows/release.yaml`, which checks it again and publishes the GitHub release from the changelog.
- **Changelog:** Keep a Changelog sections `Added`, `Changed`, `Fixed`, `Removed`; mark breaking changes **Breaking** and say what to do.
- **Test phase (before 1.0.0):** every device test that leads to a fix is a PATCH release (0.2.1, 0.2.2, ...); a new module or device is a MINOR release.
- **1.0.0** only when the main devices have run on real hardware.
- **Never delete or move a tag.** Adopted stubs and clones pin them.
- **A release changes no device by itself.** A stub (`...@v0.1.5`) keeps its tag until you edit it; a local clone follows what is checked out
  (`git pull` / `git checkout vX.Y.Z`); the firmware changes only when you compile and install it.
- **Compatibility:** `.esphome-version` is the ESPHome release this repository is tested with. Every project gets
  `esphome.min_version: "<year>.<month>.0"` of it (written by `release.py`, checked by `check.py`); CI installs exactly that version.
- **External components** (other repositories such as `esphome-kp18058`) have their own numbers and are pinned by release tag
  (`vX.Y.Z`) or full commit hash, never by branch. The pinned tag is named in the module header and in the changelog.
- **Words:** *release* = this repository's `X.Y.Z`; *revision* = hardware generation (`rev3`); *tested with* = `.esphome-version`;
  *component tag* = a pinned tag of another repository.

---

[← README](README.md) · [Catalog](docs/CATALOG.md) · [Changelog](CHANGELOG.md)
