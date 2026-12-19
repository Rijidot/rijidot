# Roadmap

## Now (pre-EVT)
- [ ] `docs/pinout.md`, `docs/http-api.md`, `docs/mcp.md`, `docs/display-format.md`
- [ ] PlatformIO board definition for ESP32-P4 + C5
- [ ] Three examples: display / camera / record-and-send
- [ ] Tester sign-up (30 units)

## T+0 — EVT bring-up (five things must work)
- [ ] record 48 kHz / 24-bit → TF card
- [ ] sync over Wi-Fi (hotspot or LAN) → host
- [ ] transcribe locally (whisper.cpp) → transcript.json
- [ ] 6-colour e-paper pages
- [ ] 4-pin dock: charge + USB sync

## Next
- [ ] Battery test report (publish the number, even if it is bad)
- [ ] Noise test report (cloth rub, wind, room tone)
- [ ] MCP server examples with WorkBuddy / other MCP clients
- [ ] Plugin API for host-side plugins

## Later
- [ ] Audio + photos / audio + video modes (camera module)
- [ ] Certified units (FCC / CE)
- [ ] Dock MCU for pan/tilt (V2, not in V1)
