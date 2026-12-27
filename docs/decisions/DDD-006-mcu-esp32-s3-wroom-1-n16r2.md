# DDD-006 — MCU module: ESP32-S3-WROOM-1-N16R2 replaces M5Stack Stamp-S3A

> **Superseded for rev A by [DDD-011](DDD-011-esp32-s31-module.md) (2026-12-27):** ESP32-S31-WROOM-1-N16R16V on the same footprint.

- Date / authoring session: 2026-10-18, Claude project thread "ESP32-S3 modules above 85 °C"
- Change: Replace the M5Stack Stamp-S3A (ESP32-S3FN8, 8 MB flash, no PSRAM) with the
  Espressif **ESP32-S3-WROOM-1-N16R2** (ESP32-S3 + 16 MB Quad-SPI flash + 2 MB Quad-SPI PSRAM,
  PCB antenna).
- Why: user decision. A bare Espressif module instead of a third-party carrier board, with
  more flash (16 MB vs 8 MB) for OTA and growth, and 2 MB PSRAM for large buffers.
- Values / parameters (Espressif ESP32-S3-WROOM-1/1U datasheet v1.8):
  - Ambient temperature: **−40 … 85 °C**. This is the **same limit as the Stamp-S3A**,
    so it does not remove the 85 °C ceiling raised in the requirements review.
    The only S3 module rated above 85 °C is `ESP32-S3-WROOM-1(U)-H4` (105 °C, 4 MB flash,
    no PSRAM). Octal-PSRAM variants (R8/R16V) are 65 °C only, so do not substitute those.
  - Supply 3.0–3.6 V, external supply ≥ 0.5 A.
  - Size 18.0 × 25.5 × 3.1 mm, 41 pads incl. EPAD (GND).
  - EN: RC delay 10 kΩ / 1 µF; never leave floating.
  - Pins: see [MCU.md](../MCU.md).
- Alternatives considered: WROOM-1-H4 (105 °C, but 4 MB flash and no PSRAM); keep Stamp-S3A.
- Implementation: `MCU.SchDoc` symbol/footprint and PCB placement to be changed by the user in
  Altium. Until then `MCU.SchDoc` still shows the Stamp-S3A and disagrees with this page.
- Status: **Decided**
