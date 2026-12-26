# DDD-010 — Second CAN bus as an assembly variant on the speed-input pins

- Date / authoring session: 2026-12-26, Claude project thread "VTG-Ctrl holiday ship plan"
- Status: **Proposal** (user asked for it 2026-12-26; schematic not yet drawn)
- Related: [DDD-002 — Turbospeed input](DDD-002-turbospeed-input.md), [DDD-006 — ESP32-S3-WROOM-1](DDD-006-mcu-esp32-s3-wroom-1-n16r2.md), [DDD-009 — power tree](DDD-009-power-tree-6v5-prereg.md)

## Change

The board is to replace a second ECU project that needs **two CAN buses** (different bit rates) but **no
turbo-speed or engine-speed inputs**. X1 (DTM13, 24 pins) is full, so CAN 2 shares the two speed-input pins
through an assembly variant:

| X1 pin | Variant `VTG` (default) | Variant with CAN 2 |
|---|---|---|
| X1.1.8 | `f_eng` (engine speed) | **CAN2_H** |
| X1.2.3 | `f_turbo` (turbo speed) | **CAN2_L** |

## Why

- The ESP32-S3 has only **one TWAI controller**, so CAN 2 needs an external controller.
- Both applications use the same board; the speed inputs and CAN 2 are never needed together.
- The ESD parts already on those pins (D12, D16: PESD2CANFD24) are CAN-rated, so they serve both variants.

## Values / parameters

| Ref (new) | Part | Notes |
|---|---|---|
| CAN 2 controller | **MCP2518FD-Q1** | On the shared SPI bus (SCK/MOSI/MISO). CS = **IO36**, INT = **IO37** (module pins 29/30; free with N16R2 quad PSRAM). Handles classic CAN and CAN FD |
| Clock | 40 MHz oscillator or crystal | per MCP2518FD datasheet |
| CAN 2 transceiver | **TJA1051T/3** (same as U3) | VCC = `5V` (CAN tracker), VIO = 3V3. Two transceivers ≈ 150 mA on the CAN tracker, within the ≤ 200–250 mA rule |
| Variant links | 0 Ω CANH → X1.1.8, CANL → X1.2.3 | Fitted only in the CAN 2 variant |
| Speed-input series R | R43 (22k, f_eng), R30 (10k, f_turbo) | **DNP** in the CAN 2 variant, so the speed front-ends don't load the bus |
| P2 (f_turbo header) | — | No jumper / not populated in the CAN 2 variant |
| Termination | 2 × 60.4 Ω + 4.7 nF split | Fitted per bus/variant as the harness requires |
| Decoupling | 100 nF at MCP2518FD VDD, 100 nF at transceiver VCC and VIO | |

## Open / verify

- Layout: keep CANH/CANL as a pair from the transceiver to X1; the variant 0 Ω and the speed-input
  footprints should sit right at the connector so the unused branch is a short stub.
- Firmware: variant detection (e.g. read MCP2518FD presence over SPI) and disable the speed-input timers.
- The other ECU's harness must use X1.1.8 / X1.2.3 for CAN 2.

## Backlinks

- [Documentation Hub](../Main.md)
