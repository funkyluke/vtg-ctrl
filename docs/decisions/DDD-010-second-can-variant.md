# DDD-010 — Second CAN bus as an assembly variant on the speed-input pins

- Date / authoring session: 2026-12-26, Claude project thread "VTG-Ctrl holiday ship plan"
- Status: **Accepted** (2026-12-26, Luke; equivalent to *Decided* in AGENTS.md terms). Drawn by Luke 2026-12-26 (SPICAN.SchDoc + MCU/DTM13 sheets); this page matches the drawn state as of 2026-12-27, see "As drawn"
- Related: [DDD-002 — Turbospeed input](DDD-002-turbospeed-input.md), [DDD-006 — ESP32-S3-WROOM-1](DDD-006-mcu-esp32-s3-wroom-1-n16r2.md), [DDD-009 — power tree](DDD-009-power-tree-6v5-prereg.md)

## Decision

- **Rev A** keeps the **ESP32-S3-WROOM-1-N16R2** and adds an **MCP2518FD-Q1** on the shared SPI bus
  (CS = IO36, INT = IO37, clock from IO42 or a 40 MHz oscillator) with a second **TJA1051T/3**. CAN 2 is
  an assembly option on **X1.1.8 (f_eng) / X1.1.5 (AIN3)**; Luke chose these two because they are adjacent
  connector pins (the first proposal used X1.2.3 / f_turbo). Turbo speed stays available in the CAN variant;
  engine speed and AIN3 are lost there.
- **Rev B candidate:** **ESP32-C5-WROOM-1** (two native CAN FD controllers). Its pin map with a
  **TCA9539** 16-bit I/O expander is worked out in the project files (`analysis/esp32-c5-swap-pin-map.md`,
  kept in the Claude project library, not in this repo): all 21 GPIOs used, the P1 UART header dropped,
  and **EN_OUT1 stays on an MCU pin (IO26)** so OUT1 can still be PWM'd (TC_RDY moves to the expander
  instead).

### MCP2518FD clock (decided 2026-12-26, Luke)

Both options are laid out; 0 Ω links select one at assembly.

- **Option A (default, try first): ESP32-S3 clocks OSC1.** LEDC output on **IO42** (glitch-free spare)
  → series resistor at the ESP pin (drawn: **R14, 22 Ω**) → short trace → OSC1. OSC2 open.
  - **20 MHz:** LEDC on XTAL_CLK (40 MHz), divider 1, 1-bit resolution → exactly 50 % duty. Straight from
    the module crystal, no PLL, safe with dynamic frequency scaling. **Default.**
  - **40 MHz:** LEDC on APB_CLK (80 MHz), divider 1, 1-bit (the ESP-IDF-documented LEDC maximum: "maximum
    available frequency is 40 MHz with duty resolution of 1 bit"). Needs a PM lock keeping APB at 80 MHz.
    Only needed for CAN FD data rates of 5 Mbit/s or more.
  - Source: ESP32-S3 TRM v1.8 §35.3.2, f = f_clk / (CLK_DIV × 2^DUTY_RES), clock = APB_CLK, XTAL_CLK or RC_FAST.
    The LEDC output goes through the GPIO matrix, so any pin works. The TRM gives no maximum GPIO-matrix frequency.
- **Option B:** 40 MHz MEMS oscillator **Y1** (DSC1001CL5-040.0000, STANDBY tied high, C68 100 nF). Y1 OUT and R14 both connect
  directly to OSC1, so exactly one of them must be DNP per variant (no extra 0 Ω link).
- **MCP2518FD external-clock limits** (DS20006027 Table 7-3, as quoted in the project thread; not re-read
  here because Microchip's download was blocked): 2–40 MHz, 45–55 % duty, rise/fall ≤ 20 ns, stabilisation up
  to 3 ms (wait for OSCRDY). No jitter spec. SPI SCK ≤ SYSCLK/2 (about 8.5 MHz practical at 20 MHz), so the MCP
  gets its own, lower SPI clock on the shared bus (ESP-IDF sets the clock per SPI device).
- **Firmware:** start the LEDC clock before the first SPI access, then reset the MCP and wait for OSCRDY.
  The clock is absent during ESP reset, boot and reflash, so CAN 2 stops (possibly mid-frame); the TJA1051's
  TXD dominant time-out keeps the bus from being held dominant. If that is not acceptable, fit option B.
- **Not used:** the dedicated CLK_OUT1..3 pins. Per the TRM they sit only on IO18/19/20, IO39/40/41 and
  IO43/44 (all taken) and can only carry I²S0/I²S1 MCLK. IO35 is not free (keepalive, see docs/MCU.md open point).
- **Verify on the prototype:** scope duty cycle and edges at OSC1.

### Note: no CPU-free cyclic CAN transmission

None of the SPI CAN controllers checked (MCP2518FD, TCAN4550) can send messages cyclically without the
CPU. Only the MCP2515's TXnRTS pins could be pulse-triggered from LEDC, but the MCP2515 is classic CAN
only, so it was not chosen.

## Change

The board is to replace a second ECU project that needs **two CAN buses** (different bit rates) but **no
turbo-speed or engine-speed inputs**. X1 (DTM13, 24 pins) is full, so CAN 2 shares the two speed-input pins
through an assembly variant. *Originally proposed on X1.1.8 / X1.2.3 (f_turbo); as drawn:*

| X1 pin | Variant `VTG` (default) | Variant `eTurbo` (CAN 2) |
|---|---|---|
| X1.1.8 (`con1.8`) | `f_eng` (engine speed) via **R59** 0 Ω | **CAN2.CANH** via **R61** 0 Ω |
| X1.1.5 (`con1.5`) | `AIN3` (analog input) via **R60** 0 Ω | **CAN2.CANL** via **R62** 0 Ω |

Luke chose X1.1.5 / X1.1.8 because they are adjacent pins (good for a twisted pair in the harness).

## Why

- The ESP32-S3 has only **one TWAI controller**, so CAN 2 needs an external controller.
- Both applications use the same board; the speed inputs and CAN 2 are never needed together.
- The ESD part already on those pins (D12: PESD2CANFD24 on con1.5 / con1.8) is CAN-rated, so it serves both variants.

## Values / parameters

| Ref (new) | Part | Notes |
|---|---|---|
| CAN 2 controller | **U4** MCP2518FD (drawn: MCP2518FDT-E/SL, SOIC-14; the -Q1 automotive grade is an option) | On the shared SPI bus (SCK/MOSI/MISO). CS = **IO36**, INT = **IO37** (module pins 29/30; free with N16R2 quad PSRAM). Handles classic CAN and CAN FD |
| Pull-ups | **R58** 10k on SPI.CS4 (nCS), **R57** 10k on can2_nInt | MCP deselected while IO36 floats at boot |
| Clock | **A:** IO42 (`can2_clk`) → **R14** 22 Ω → OSC1 (`MCP-clkin`) **or B:** **Y1** 40 MHz oscillator | One of R14 / Y1 DNP per variant, see "MCP2518FD clock". OSC2 open |
| CAN 2 transceiver | **U12** TJA1051T/3 (same as U3) | VCC = `5V` (CAN tracker), VIO = 3V3. Two transceivers ≈ 150 mA on the CAN tracker, within the ≤ 200–250 mA rule |
| Variant links | **R61** 0 Ω CAN2.CANH → X1.1.8, **R62** 0 Ω CAN2.CANL → X1.1.5 | Fitted only in `eTurbo` (DNP in `VTG`) |
| Front-end links | **R59** 0 Ω X1.1.8 → f_eng, **R60** 0 Ω X1.1.5 → AIN3 | **DNP** in `eTurbo`, so the f_eng and AIN3 front-ends don't load the bus |
| f_turbo | unchanged | turbo speed stays available in both variants |
| Termination | **R55/R56** 2 × 60.4 Ω + **C65** 4.7 nF split (CAN 2) | Fitted per bus/variant as the harness requires |
| Decoupling | **C64** 100 nF at U4 VDD, **C68** 100 nF at Y1; transceiver U12 decoupling not checked from the netlist | |

## As drawn (netlist check 2026-12-27, altium-monkey on copies, before Luke's commit)

- OK: IO36 → SPI.CS4 → U4 nCS; IO37 → can2_nInt → U4 nINT; IO42 → can2_clk → R14 → OSC1. SPI not swapped
  (IO12 SCK, IO11 → SDI, IO13 ← SDO). U4 TXCAN → U12 TXD, RXCAN ← U12 RXD. U12 VCC 5V, VIO 3V3, S GND.
  CAN2.CANH = U12.7, R55, R61; CAN2.CANL = U12.6, R56, R62. CAN 1 (U3, R1/R2/C6, D18) is separate.
- U4 pins 3 (CLKO), 5 (OSC2), 8/9 (INT1/INT0 GPIO) are unconnected: OSC2 open is right for an external clock;
  firmware sets GPIO0/1 to outputs (or add pull-downs).
- Variants: `VTG` DNP = L2, P2, P1, **Y1, R61, R62** (so VTG runs the MCP from the ESP clock, CAN 2 off X1).
  `eTurbo` DNP = **R59, R60**, L2, **C64, Y1, C68** (set 2026-12-27): f_eng / AIN3 front-ends off the bus, MCP clocked
  from the ESP via R14, no clock contention in either variant.
  **Open:** C64 and C68 are the only two 100 nF (3V3–GND) caps on the SPICAN sheet; with both DNP the MCP2518FD
  has **no local decoupling in eTurbo**. Keep whichever one sits at U4 VDD fitted in eTurbo (the netlist cannot tell placement).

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
