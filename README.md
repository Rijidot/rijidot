# Rijidot — for the days you almost forgot

Rijidot (*rìjì* 日记 is Chinese for diary; the dot is the disc) is a 46.5 mm round device you wear on a cord or a collar clip. It records audio by default,
keeps the camera off unless you switch modes on your phone, and hands the files to your own
computer, NAS, or WorkBuddy on your phone — where your own agent reads them over MCP.

Chinese name: **瑞吉豆** (ruì jí dòu) — same sound as *ri-ji-dot*.

Not a consumer gadget with a cloud account: the firmware is open (GPL-3.0), the protocol is
documented, and you choose where the data lands.

**Website** — https://rijidot.com · https://rijidot.com/en · interactive demo: https://rijidot.com/en/demo
**Domains** — `rijidot.com` is the primary site (this repo's Homepage). `zha.life` is our older
alias: it stays registered and 301-redirects every path to `rijidot.com`, so old links keep working.

## Repository layout

```
firmware/    ESP-IDF project (P4 main + C5 coprocessor) — GPL-3.0
  components/{hal,board,app,service}   hal = interfaces, board = bring-up, app = modes/pages, service = sync/ble/ha
host/        host-side tools + MCP server — MIT
docs/        architecture, pinout, http-api, mcp, display-format — CC-BY-4.0
examples/    three minimum examples
hardware/    what is public about the board (block diagram, pinout) — schematic not released
tools/       dev scripts (image → 6-colour, preview, logs)
```

## Status (early — read this first)

- ✅ Runs on a **dev board**: audio recording (10-min WAV segments), camera capture, 6-colour
  e-paper UI, LAN upload, an MCP server (4 tools), local transcription with whisper.cpp
- 🚧 **Real board in fabrication**: ESP32-P4 + C5, 6-layer 44.3 mm round PCB, 2MP camera,
  4-pin dock, dual digital mics, IMU, speaker
- ❌ **Not measured yet**: battery life (584 mAh), cloth-rub / wind noise, hotspot auto-switching,
  dock USB 2.0 HS throughput, certification (FCC / CE)

## Hardware (target)

| Part | Detail |
|---|---|
| MCU | ESP32-P4 (in-package PSRAM) + 32 MB flash (A/B OTA) |
| Radio | ESP32-C5 module (8 MB flash), Wi-Fi 6 dual-band + BLE, SDIO to P4, power-gated by P4 |
| Audio in | 2 digital mics, 48 kHz / 24-bit |
| Audio out | I2S amp + speaker |
| Camera | 2 MP (MIPI-CSI), power-gated, **off by default** |
| Motion | IMU (ICM-42670), interrupt wake |
| Display | 1.18" six-colour e-paper, 206×240 |
| Storage | microSD (data) + 32 MB flash (system + OTA) |
| Power | 584 mAh, USB-C, 4-pin dock (VBUS · GND · D+ · D−) |
| Control | 2 keys + red record switch: off = stop recording **and** cut mic power |

## How data moves

- **BLE** — pairing, provisioning, control, status, short messages
- **Wi-Fi** — bulk sync (phone hotspot or home LAN), resumable + checksum
- **Dock (USB)** — charge + archive

No vendor cloud. No account. No subscription. You choose where the data lands; if you use
WorkBuddy's cloud mode, audio and text go to that service — we say so plainly.

## MCP tools

`zha_search` · `zha_day` · `zha_todos` · `zha_screen`

## Docs
- [Why ESP32-P4 + C5 (and not S3 + C6)](docs/why-p4-c5.md)
- [Architecture](docs/architecture.md) · [MCP tools](docs/mcp.md) · [HTTP API](docs/http-api.md) · [Pinout (draft)](docs/pinout.md) · [Display format](docs/display-format.md)

## Community

- **Discussions** (questions, ideas, show and tell): https://github.com/Rijidot/rijidot/discussions
- **Issues** (bugs, hardware reports): use the templates
- Ground rules: [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## Known risks (we would rather you hear this from us)

1. Cloth-rub and wind noise at chest position — dual mic + AEC alone will not fix it
2. Battery life unmeasured. Do not trust any "12 hours" claim, including from us, yet
3. Hotspot / LAN auto-switching is not stable
4. 4-pin dock: contact resistance and USB 2.0 HS signal integrity
5. C5 power gating: wake latency vs. power
6. microSD endurance (terabytes/year) and power-loss safety
7. No certification yet — do not import these into a regulated market

## What we would like help with

10–30 testers to wear it for 7 days and report noise samples, failed sync logs, battery numbers.
Issues and PRs welcome; see `docs/` for the protocol and `ROADMAP.md` for what is next.

## License

- Firmware: **GPL-3.0** (see `LICENSE`)
- Host tools / MCP server: **MIT** (see `host/LICENSE`)
- Protocol & pinout docs: **CC-BY-4.0**
- Hardware design files (schematic, PCB, BOM): not released
- "札" / "Rijidot" and the logo are trademarks and are not covered by these licenses
