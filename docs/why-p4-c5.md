# Why ESP32-P4 + C5 (and not S3 + C6) for a pocket recorder

Building a 46.5 mm disc: 48 kHz/24-bit dual digital mics, 2 MP camera (MIPI), 1.18" six-colour e-paper (206×240), microSD, 584 mAh, 4-pin dock. Here's the chip choice, written down so someone can tell me it's wrong.

**Requirements**: dual mic 48k/24-bit; 2 MP camera, power-gated (off by default); 6-colour e-paper over SPI; write 3–12 GB/day to microSD over SDMMC 4-bit; occasional 1080p clips; Wi-Fi 6 dual-band + BLE.

**Why not S3**
1. **No H.264 encoder.** ESP-IDF's `examples/peripherals/h264` targets ESP32-P4 (64–1920 × 64–1080, 1–60 fps, 64k–10 Mbps). Software encoding 1080p on S3 isn't realistic for us.
2. **Camera interface**: S3 has DVP on LCD_CAM; P4 has MIPI-CSI — 2 MP modules are mostly MIPI now and it saves IOs.
3. **PSRAM**: P4 has system-in-package variants with PSRAM + flash ("Espressif produces both modules and system-in-package chips that integrate compatible PSRAM and flash"), which is what makes a 44.3 mm board feasible.

**Why C5 not C6**
- C6 is 2.4 GHz only. **C5 is dual-band 2.4/5 GHz Wi-Fi 6 + BLE + 802.15.4.** We want 5 GHz for bulk sync of 3–12 GB (still unmeasured on our hardware).
- `espressif/esp_hosted` 3.1.0 lists `esp32c5` in targets; its changelog mentions "P4X Function EV board with a C5 co-processor" and "host/sdio: link up 220 ms sooner (ESP32-P4 + ESP32-C5: 304 → 84 ms)".

**The cost**: P4 has no radio — you add a co-processor over SDIO (esp-hosted), i.e. a second firmware and a version-matching problem. We also gate C5's EN/RESET from P4 (off by default) — good for standby, but wake latency has to be measured.

**Transfer path (a correction we made)**: BLE cannot move audio (48k/24-bit ≈ 518 MB/hour). So: BLE = pairing/provisioning/control; Wi-Fi = bulk sync (phone hotspot or home AP, resumable + checksum); 4-pin USB dock = charge + archive.

**Still unmeasured**: SDIO/Wi-Fi throughput, C5 power-up time, real battery life at 48k/24-bit, cloth-rub and wind noise.

Repo (README, architecture, pinout draft; firmware GPL-3.0): https://github.com/Rijidot/rijidot
