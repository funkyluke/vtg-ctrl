# DDD-010 — Second CAN bus as an assembly variant on the speed-input pins

- Date / authoring session: 2026-12-26, Claude project thread "VTG-Ctrl holiday ship plan"
- Status: **Accepted** (2026-12-26, Luke; equivalent to *Decided* in AGENTS.md terms). Schematic not yet drawn; Luke adds it himself
- Related: [DDD-002 — Turbospeed input](DDD-002-turbospeed-input.md), [DDD-006 — ESP32-S3-WROOM-1](DDD-006-mcu-esp32-s3-wroom-1-n16r2.md), [DDD-009 — power tree](DDD-009-power-tree-6v5-prereg.md)

## Decision

- **Rev A** keeps the **ESP32-S3-WROOM-1-N16R2** and adds an **MCP2518FD-Q1** on the shared SPI bus
  (CS = IO36, INT = IO37, 40 MHz clock) with a second **TJA1051T/3**. CAN 2 is an assembly option on
  X1.1.8 / X1.2.3 with **R43 and R30 DNP**, as described below. Luke adds it to the schematic himself.
- **Rev B candidate:** **ESP32-C5-WROOM-1** (two native CAN FD controllers). Its pin map with a
  **TCA9539** 16-bit I/O expander is worked out in the project files (`analysis/esp32-c5-swap-pin-map.md`,
  kept in the Claude project library, not in this repo): all 21 GPIOs used, the P1 UART header dropped,
  and **EN_OUT1 stays on an MCU pin (IO26)** so OUT1 can still be PWM'd (TC_RDY moves to the expander
  instead).

### Note: no CPU-free cyclic CAN transmission

None of the SPI CAN controllers checked (MCP2518FD, TCAN4550) can send messages cyclically without the
CPU. Only the MCP2515's TXnRTS pins could be pulse-triggered from LEDC, but the MCP2515 is classic CAN
only, so it was not chosen.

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

## Alternative considered: ESP32-C5-WROOM-1 (2 native CAN FD controllers)

Checked 2026-12-26 against the ESP32-C5-WROOM-1/1U datasheet v1.3 and the ESP32-C5 datasheet v1.5. No hard blocker, but not worth it for rev A:

- **GPIOs:** 21 GPIOs on the module with PSRAM (IO15 is the PSRAM CS), 22 without. Today's S3 design uses 29 MCU signals, 31 with two native CAN pairs. That's about 10 short, so the slow signals (TC FLT, ST_OUT1, buck_pg, Mot.nSLEEP/nFAULT/DIR, TC_RDY, …) would need a second I/O expander plus an INT line. keepalive stays on the MCU.
- **Strapping:** 7 of the 21 GPIOs are strapping pins (GPIO2, 3, 7, 25, 26, 27, 28). The boot button moves to GPIO28 (low = download mode). Nothing that is pulled low may sit on GPIO27/28.
- **Temperature:** every module variant is −40…85 °C, the same as the S3 module. 105 °C applies only to the bare chip, so this gains nothing for the 85 °C board limit.
- **Peripherals:** fine. 2× CAN FD, one general-purpose SPI (enough for the ADC/TC on one bus), I2C, PCNT, MCPWM, RMT (WS2812B), USB Serial/JTAG. Peak current 313 mA (2.4 GHz TX), 3.0–3.6 V supply. Supported by stable ESP-IDF (v6.1.x).
- **Effort:** new footprint (18 × 27.5 mm, 29 pads + EPAD), re-routing the MCU area of an already routed PCB, plus the expander. About 2 days, against about 8 parts for the MCP2518FD.

Candidate for rev B.

## Backlinks

- [Documentation Hub](../Main.md)
