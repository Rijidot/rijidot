# firmware/ — device firmware (GPL-3.0)

ESP-IDF project for **ESP32-P4** (main) + **ESP32-C5** (radio co-processor, esp-hosted over SDIO).

```
firmware/
├── main/                  entry point, app_state machine, OTA
└── components/
    ├── hal/               interfaces only: display / storage / camera / audio_in / audio_out / power / input
    ├── board/             board bring-up: pins, rails, panel (HX5325), camera (OV5460), IMU (ICM-42670)
    ├── app/               pages, recorder, camera modes, sync client
    └── service/           wifi/ble provisioning, mcp bridge, ha push, guardian
```
- **hal/** is the only layer that touches registers — swapping boards means new `board/` only.
- Not pushed yet: the current firmware lives on a dev board and is being refactored into this layout.
- Coprocessor firmware (C5, esp-hosted slave) goes in `coprocessor-c5/`.
