# MCU

> Pinning read back from the project netlist and PcbDoc on 2026-12-28 (S31 rev A as drawn, altium-monkey on copies).
> Earlier S3 tables: commit 329501b (2026-12-27), 2026-12-12.

## Role

Onboard processing for VTG-Ctrl: sensor inputs (turbo speed, thermocouple, external ADCs),
VTG actuator control (DRV8874), high-side switch, CAN, status LEDs.

Module: **ESP32-S31-WROOM-1-N16R16V** (MOD1; 16 MB quad flash, 16 MB octal PSRAM in-package, PCB antenna),
per [DDD-011](decisions/DDD-011-esp32-s31-module.md). Footprint `ESP32-S31-WROOM-1`: pads 1–40 + EPAD at the same
positions as the old S3 footprint; inner pads 42–61 present, no net. Two native CAN FD controllers (CAN 1 + CAN 2).

## Pin assignment (as drawn, sorted by GPIO)

| GPIO | Pad | Signal | Goes to | Note |
|---|---:|---|---|---|
| EN | 3 | ESP-RESET | SW_RESET1, R7 10 k + C8 1 µF | |
| IO0 | 8 | SPI.CS2 | U10 W25Q128 nCS, R47 10 k pull-up | |
| IO1 | 9 | SPI.CS3 | U5 MAX31856 nCS, R48 10 k pull-up | |
| IO2 | 4 | spare | TP1 | |
| IO3 | 5 | `ST_OUT1` | U19 BTS452 ST, R29 10 k pull-up | |
| IO4 | 6 | `EN_OUT1` | U19 BTS452 IN, R54 100 k pull-down | LEDC PWM possible |
| IO5 | 7 | `buck_pg` | U13 LM5164 PGOOD, R21 10 k pull-up | |
| IO6 | 10 | I2C.SDA | U1, U2 TMP100, U7 MCP4725, U15, U17, U20 INA226 | R16 2.49 k pull-up |
| IO7 | 11 | I2C.SCL | same | R15 2.49 k pull-up |
| IO20 | 15 | PU_EN0 | Q4 TR1 → EN_PU0 → Q3.1 | [DDD-012](decisions/DDD-012-pu-en-direct-drive.md), high = pull-up on |
| IO21 | 16 | PU_EN1 | Q4 TR2 → EN_PU1 → Q3.2 | DDD-012 |
| IO22 | 17 | `f_turbo_mcu` | U21 SN74LVC1G17 Y, P2.4 | PCNT |
| IO23 | 18 | PU_EN2 | Q5 TR1 → EN_PU2 → Q3.3 | DDD-012 |
| IO24 | 19 | SPI.MOSI | U5, U8 ADC128S052, U10 | GPIO matrix |
| IO25 | 20 | SPI.SCK | U5, U8, U10 | GPIO matrix |
| IO33 / IO34 | 13 / 14 | ESP-USB_N / _P | J2 USB-C via R8 / R6 22 Ω | USB Serial/JTAG (flash, console, debug) |
| IO35 | 12 | `f_eng_mcu` | U24 SN74LVC1G17 Y | PCNT |
| IO36 | 21 | SPI.MISO | U5, U8, U10 | **VDD_SPI strap: never pull low**; all CS have pull-ups |
| IO37 | 22 | SPI.CS1 | U8 ADC128S052 nCS, R49 10 k pull-up | JTAG-source strap (ignored, eFuse unburnt) |
| IO38 | 23 | CANtx | U3 TJA1051 TXD | CAN FD controller 1 |
| IO39 | 24 | CANrx | U3 TJA1051 RXD | |
| IO40 | 25 | WLED0 | D1 DI (WS2812B chain D1–D8) | RMT |
| IO42 | 28 | keepalive | R42 10 k → D17 (power hold) | |
| IO43 | 29 | CANtx2 | U12 TJA1051 TXD | CAN FD controller 2 ([DDD-011](decisions/DDD-011-esp32-s31-module.md)) |
| IO44 | 30 | CANrx2 | U12 TJA1051 RXD | |
| IO45 | 31 | Mot.DIR | U6 DRV8874 PH/IN2 | |
| IO46 | 32 | Mot.nFAULT | U6 nFAULT, R17 10 k pull-up | |
| IO47 | 33 | Mot.nSLEEP | U6 nSLEEP | DRV8874 pulls down internally |
| IO54 | 34 | Mot.PWM | U6 EN/IN1 | LEDC / MCPWM |
| IO55 | 35 | PU_EN3 | Q5 TR2 → EN_PU3 → Q3.4 | DDD-012 |
| IO56 | 38 | PU_EN4 | Q6 TR1 → EN_PU4 → Q3.5 | DDD-012 |
| IO57 | 39 | `KL15_det` | R50 100 k / R51 33.2 k divider, D25 BAT54S clamp, C24 | ADC2_CH3_P (works with Wi-Fi on) or digital |
| IO58 / IO59 | 37 / 36 | TXD0 / RXD0 | P1 header (3-pin, pin 3 = GND) | UART0, ROM log at boot |
| IO60 | 26 | — | open | boot strap (internal pull-up) |
| IO61 | 27 | ESP-BOOT0 | SW_BOOT1, R3 10 k pull-up | boot strap, boot button |

Not connected: inner pads 42–61 (IO8–19, USB HS, IO48–53). Spare: pad 4 (IO2, on TP1).
Removed with DDD-011/012: U4 MCP2518FD, Y1, U9 PCA9538, MAX31856 FAULT/DRDY lines (U5 pins 13/7 open).

DRV8874 IPROPI is read by the external ADC (`AIN8`), not by the ESP32.

## Pin rules (S31)

- Straps: IO61 (boot, pull-up + button), IO60 (boot / ROM log, leave open), IO36 (VDD_SPI, never low at reset),
  IO37 (JTAG source, only with eFuse). Latched ≥ 3 ms after EN rises.
- USB Serial/JTAG on IO33/IO34; UART0 on IO58 (TX) / IO59 (RX) toggles at boot.
- IO20–25 are in the VDDPST_SD domain: 3.3 V by default, do not switch it to 1.8 V in firmware.
- No power-up glitch table is published for the S31; all used GPIOs are high-Z without pull at reset.
  Measure keepalive, CAN TX, EN_OUT1, motor pins and PU_EN at power-up on the first board.
- Details: [DDD-011](decisions/DDD-011-esp32-s31-module.md), "Strapping and power-up state".

## Firmware to-dos

- TWAI/CAN FD: controller 1 on IO38/39, **controller 2 on IO43/IO44**; confirm the ESP-IDF CAN FD driver for both.
- PU_EN0…4: **ESP high = pull-up on** (inverted vs. the old PCA9538), all off at reset.
- MAX31856: no FAULT/DRDY; poll and burst-read result + fault status register ([DDD-012](decisions/DDD-012-pu-en-direct-drive.md)).
- PCA9538 (I²C 0x70) no longer on the bus.

## Open points (doc ↔ file, per AGENTS.md §1)

1. ~~Turbo speed bypasses the conditioner~~ — resolved by 2026-12-27: IO9 = `f_turbo_mcu` = U21 74LVC1G17 Y.
2. ~~TCA9539 on a separate I²C net~~ — resolved by 2026-12-27 (U9 PCA9538), then removed 2026-12-28 by [DDD-012](decisions/DDD-012-pu-en-direct-drive.md).
3. ~~WS2812B on 5 V with 3.3 V data (VIH = 0.7 × VDD) marginal~~ — closed 2026-12-26 by Luke: the WS2812B variant used accepts 3 V data minimum (as relayed in the project thread; datasheet not re-read here).
4. ~~`EN_OUT1` has no pull-down~~ — resolved by 2026-12-27: R54 100 k to GND.
5. ~~keepalive pin missing from this table~~ — resolved 2026-12-27.

## Files

- `MCU.SchDoc`
- `MCU.Harness`

## Backlinks

- [Documentation Hub](Main.md)
- [Motor Driver](Motor-Driver.md)
- [Turbo Speed](Turbospeed.md)
