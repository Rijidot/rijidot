# Pinout (draft — to be filled when EVT board returns)

> Hardware schematic / PCB / BOM are **not** released. This page documents only what an
> external accessory or a plugin needs to know.

## Power domains (planned)
| Rail | Controlled by | Notes |
|---|---|---|
| Camera | P4 GPIO | off by default |
| Microphone | P4 GPIO | off when red switch is at "stop" |
| ESP32-C5 | BQ25123 rail + P4 GPIO (EN) | off unless radio needed |

## Expansion header (planned)
| Pin | Function | Notes |
|---|---|---|
| 1 | 3V3 | |
| 2 | GND | |
| 3 | I2C SDA | pull-up on board |
| 4 | I2C SCL | pull-up on board |
| 5 | GPIO | |
| 6 | GPIO | |
| 7 | 5V | |

## Debug / test points (planned)
3V3 · GND · EN · BOOT · UART0 TX/RX · camera rail · mic rail · C5 EN · battery current sense (0.1Ω)
