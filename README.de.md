# esphome-configs

[English](README.md) · [Katalog](docs/CATALOG.md) · [Conventions](CONVENTIONS.md) · [Changelog](CHANGELOG.md)

Wiederverwendbare ESPHome-Packages und adoptierbare Geräte-Configs.

## Aufbau

| Ordner | Inhalt |
| --- | --- |
| `core/` | api, ota, wifi |
| `hardware/` | Bausteine nach Funktion (Boards, Sensoren, Leistungsmessung, Licht ...) |
| `i18n/` | sichtbare Texte (`en` vollständig, `de` überschreibt) |
| `projects/` | komplette Geräte, über das ESPHome-Dashboard adoptierbar |
| `templates/` | Vorlagen für neue Dateien |

## Gerät adoptieren

1. **Flashen:** Gerät mit einer Config aus `projects/` flashen (oder den Web-Installer nutzen, wenn es einen gibt).
2. **Adoptieren:** Im ESPHome-Dashboard erscheint es als *discovered*, auf *Adopt* klicken.
3. **Prüfen:** Deine `secrets.yaml` braucht `wifi_ssid` und `wifi_password` (siehe `secrets.example.yaml`).

Das Dashboard legt einen kleinen Stub in deinen ESPHome-Ordner. Er zeigt auf eine Datei dieses Repositorys und pinnt einen Release-Tag:

```yaml
substitutions:
  name: plug-m-rev3
  friendly_name: Shelly Plug M Gen3

packages:
  ioxys.plug-m-rev3: github://oxynatOr/esphome-configs/projects/plug-m/rev3.yaml@v0.2.0

esphome:
  name: ${name}
  friendly_name: ${friendly_name}

api:
  encryption:
    key: <vom Dashboard erzeugt>

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
```

- **Eigene Einstellungen** kommen unter den Stub (`substitutions:` für Grenzwerte, zusätzliche `packages:`); sie gelten vor dem Projekt.
- **Aktualisieren:** den Tag ändern (`@v0.2.0` auf das neuere Release) und die Firmware installieren. Ein neues Release ändert kein Gerät von selbst.
- **Umbenannte Dateien:** Hardware-Revisionen heißen seit 0.2.0 `rev<N>` (aus `v3` wurde `rev3`). Ein unter dem alten Namen adoptiertes Gerät
  muss neu adoptiert werden, siehe [Changelog](CHANGELOG.md).

## Aus dem eigenen ESPHome-Ordner nutzen

Das Repository in deinen ESPHome-Konfigurationsordner klonen (z. B. `\\ha-host\config\esphome\esphome-configs\`).
Der Builder zeigt nur YAML-Dateien im obersten Ordner als Geräte an, der Klon stört die Geräteliste also nicht.
Deine Geräte-Datei bindet dann ein Projekt ein und überschreibt, was du brauchst:

```yaml
substitutions:
  plug_max_current: "12"

packages:
  device: !include esphome-configs/projects/plug-m/rev3.yaml
```

Änderungen im Klon gelten sofort; `git pull` aktualisiert ihn, `git checkout v0.2.0` pinnt ihn auf ein Release.

## Einen einzelnen Baustein ohne Klon nutzen

Ein Baustein lässt sich direkt von GitHub holen, in der langen Form (`url:`, `ref:`, `files:`, optional `vars:`). Die Kurzform
`github://` kann kein `vars:`. Dateien dieses Repositorys binden sich mit relativen Pfaden gegenseitig ein, ein Tag bringt also alles mit, was ein Baustein braucht:

```yaml
packages:
  i18n:
    url: https://github.com/oxynatOr/esphome-configs
    ref: v0.2.0
    files:
      - i18n/en.yaml
  bme280:
    url: https://github.com/oxynatOr/esphome-configs
    ref: v0.2.0
    files:
      - path: hardware/sensors/bme280.yaml
        vars:
          bme280_address: 0x77
```

## Sprache

Das Sprach-Package nach dem Basis-Package einbinden, für Englisch die Zeile weglassen:

```yaml
packages:
  i18n_base: !include esphome-configs/i18n/en.yaml
  i18n_lang: !include esphome-configs/i18n/de.yaml
```

Home-Assistant-Entity-IDs entstehen aus dem Namen, ein in anderer Sprache adoptiertes Gerät bekommt andere IDs.

## Was enthalten ist

[docs/CATALOG.md](docs/CATALOG.md) listet jedes Package mit Zweck, Chip und Voraussetzungen (aus den Datei-Köpfen erzeugt).
Fertige Geräte liegen in `projects/`, `examples/` zeigt, wie einzelne Bausteine kombiniert werden.

| Gerät | Chip | Seite (englisch) |
| --- | --- | --- |
| Shelly Plug S Gen3 | ESP32-C3 | [docs/plug-s-rev3.md](docs/plug-s-rev3.md) |
| Shelly Plug M Gen3 | ESP32-C3 | [docs/plugs.md](docs/plugs.md#shelly-plug-m-gen3) |
| Shelly Power Strip 4 Gen4 | ESP32-C6 | [docs/power-strip-rev4.md](docs/power-strip-rev4.md) |
| Shelly PM Mini Gen3 | ESP32-C3 | [docs/plugs.md](docs/plugs.md#shelly-pm-mini-gen3) |
| Shelly Multicolor Bulb E27 Gen3 | ESP32-C3 | [docs/multicolor-bulb-rev3.md](docs/multicolor-bulb-rev3.md) |
| Shelly Duo Bulb E27 Gen3 | ESP32-C3 | [docs/duo-bulb-rev3.md](docs/duo-bulb-rev3.md) |
| NOUS A1T | ESP8266 | [docs/plugs.md](docs/plugs.md#nous-a1t) |
| Gosund SP1 | ESP8285 | [docs/plugs.md](docs/plugs.md#gosund-sp1) |
| Meross-artiger Stecker (CSE7766) | ESP8266 | [docs/plugs.md](docs/plugs.md#meross-style-plug-cse7766) |

Einige Geräte haben ein zweites adoptierbares Projekt `rev<N>-full` mit den optionalen Paketen (Plug S, Plug M: Failsafe; Multicolor Bulb: Effekte).
Es hat einen eigenen Projektnamen und ist deshalb im Dashboard ein anderes Gerät.

Kleine Geräte teilen sich eine Seite pro Klasse (`docs/plugs.md`); ein Gerät mit Add-ons oder eigenem Installationsweg hat eine eigene Seite.

| Funktion | Seite (englisch) |
| --- | --- |
| Energiezähler und die Kalibrierung des BL0942 zur Laufzeit | [docs/power-monitoring.md](docs/power-monitoring.md) |
| PID-Regler für Lüfter und Heizung, Autotune | [docs/controllers.md](docs/controllers.md) |
| Pytes-E-Box-Batterien | [docs/batteries.md](docs/batteries.md) |
| BME280, BMP280, BME680, BSEC2, DS18B20, NTC | [docs/sensors.md](docs/sensors.md) |

ESPHome auf ein Shelly zu bringen, das noch die Original-Firmware nutzt, erledigt [free-shelly-ota](https://github.com/oxynatOr/free-shelly-ota);
die Geräteseiten dort enthalten Befehle und Logzeilen. Die Geräteseiten hier sagen nur, was in die ESPHome-Config gehört.

## Mehrere Instanzen

Batterien, PID-Lüfter und BME680-Sensoren werden pro Instanz mit `vars:` eingebunden und sind jeweils ein eigenes Sub-Gerät
in Home Assistant, siehe [CONVENTIONS.md](CONVENTIONS.md#multi-instance-modules-and-sub-devices).

## Versionen

Eine Nummer für das ganze Repository (`VERSION`, Git-Tag `vX.Y.Z`, `esphome.project.version` jedes Projekts). Ein Fix ist ein
Patch-Release, ein neuer Baustein oder ein neues Gerät ein Minor-Release, siehe [CONVENTIONS.md](CONVENTIONS.md#versioning).
Adoptierte Geräte pinnen einen Tag (`...@v0.2.0`) und ändern sich erst, wenn du den Tag änderst und die Firmware installierst;
ein lokaler Klon folgt dem, was ausgecheckt ist. Getestet mit der ESPHome-Version aus `.esphome-version`.

## Mitarbeit

[CONVENTIONS.md](CONVENTIONS.md) lesen, dann `python scripts/check.py` (Konventionen) und
`python scripts/check.py --esphome` (ESPHome-Prüfung) ausführen. Releases: `python scripts/release.py`.

---

[English](README.md) · [Katalog](docs/CATALOG.md) · [Conventions](CONVENTIONS.md) · [Changelog](CHANGELOG.md)
