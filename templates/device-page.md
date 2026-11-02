<!-- Template for a device page in docs/. Copy it to docs/<device>-rev<N>.md and replace everything in <angle brackets>.
     Small devices do not get their own file: they become a "## <Device>" section of the class page docs/<class>.md
     (one level deeper, same headings as "###"). See CONVENTIONS.md, Documents. Delete this comment. -->
# <Device name>

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)

Packages for the **<Device name>** (<chip>, <what is on the board in one line>).
<Where it comes from if it was moved or ported, otherwise leave this line out.>

> [!NOTE]
> <Test status in plain words: what ran on a real device and when, what only passed `python scripts/check.py --esphome` or compiled,
> what was not checked. Write "not confirmed" for everything that was not measured.>

## Before you start

- [ ] this repository is cloned into your ESPHome folder as `esphome-configs/` (see the [README](../README.md#use-it-from-your-own-esphome-folder)), or the device is adopted from `projects/<name>/rev<N>.yaml`
- [ ] `secrets.yaml` has `wifi_ssid` and `wifi_password`
- [ ] <one more check that really matters for this device, for example UART access as your way back>

## Files

| File | Purpose |
| --- | --- |
| `projects/<name>/rev<N>.yaml` | Adoptable device: ties the packages below together |
| `hardware/<class>/<name>/rev<N>.yaml` | Hardware: <board, pins, outputs> |

## ESPHome config

```yaml
packages:
  device: !include esphome-configs/projects/<name>/rev<N>.yaml
```

## Pins

| Function | Pin | Source |
| --- | --- | --- |
| <Relay> | `<GPIOn>` | <stock boot log, devices.esphome.io, owner's device, not confirmed> |

## Flash it

<Shelly with stock firmware: link to the free-shelly-ota device page, then add the `ota-stock-layout.yaml` package as in docs/duo-bulb-rev3.md.
Any other device: serial flashing with the ESPHome web installer or `esphome run`, and one sentence on how to get into flash mode.
Leave the section out if there is nothing device specific to say.>

## Notes for this device

- **<Fact.>** <Rest of the sentence.>

---

[← README](../README.md) · [Catalog](CATALOG.md) · [Conventions](../CONVENTIONS.md)
