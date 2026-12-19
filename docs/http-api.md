# Device HTTP API (draft)

| Endpoint | Method | Purpose |
|---|---|---|
| `/state` | GET | mode, photoPerHour, rec, photos, audios, battPct |
| `/config?mode=audio&#124;audio_photo&#124;audio_video` | POST | 1 record only (default) / 2 + photos (timed) / 3 + video |
| `/config?photo_per_hour=2&#124;6&#124;12` | POST | timed capture rate in mode 2 |
| `/rec/start` · `/rec/stop` | POST | run / stop according to the current mode |
| `/capture` | GET | extra still (mode 2) |
