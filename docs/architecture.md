# Architecture

```
        ┌──────────────────────────── device ────────────────────────────┐
mic×2 ──▶│ ESP32-P4 (PSRAM + 32MB flash, A/B OTA)                         │
OV5460 ─▶│  hal/ → board/ → app/ (modes, pages) → service/ (sync, ha)    │
IMU ────▶│        │ SDIO                                                  │
speaker ◀│  ESP32-C5 (Wi-Fi 6 2.4/5G + BLE, power-gated by P4)           │
e-paper ◀│  TF card (SDMMC 4-bit, data only)  4-pin dock (VBUS/GND/D±)   │
        └───────────────────────────────────────────────────────────────┘
             │ BLE: pair / provision / control / status
             │ Wi-Fi: bulk sync (phone hotspot or home LAN), resumable + checksum
             │ USB 4-pin dock: charge + archive
             ▼
   phone (WorkBuddy) · your computer · NAS   ──▶ MCP tools ──▶ your agent
```

## Rules we hold ourselves to
1. Camera power and mic power are **GPIO-switched**; default is off.
2. Red switch at "stop" = stop recording **and** cut mic power (not a software mute).
3. No LLM on the device; ASR/LLM run on phone / computer / NAS.
4. No vendor cloud; data destination is chosen by the user (and stated plainly).
5. Text-based protocol; every sync verifies size + checksum.
