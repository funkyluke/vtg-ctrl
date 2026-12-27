# MCU

> Pinning read back from the project netlist on 2026-12-27 (commit 329501b, altium-monkey on copies; earlier table: 2026-12-12).
> Rationale: `drafts/MCU-pin-assignment.md` in the project files (proposal that this pinning follows).

## Role

Onboard processing for VTG-Ctrl: sensor inputs (turbo speed, thermocouple, external ADCs),
VTG actuator control (DRV8874), high-side switch, CAN, status LEDs.

Module: **ESP32-S3-WROOM-1-N16R2** (MOD1; ESP32-S3R2, 16 MB quad flash, 2 MB quad PSRAM,
PCB antenna). MOD1A = power, MOD1B = IO.

> **Module change pending — [DDD-011](decisions/DDD-011-esp32-s31-module.md) (Decided 2026-12-27):** rev A moves to the
> **ESP32-S31-WROOM-1-N16R16V** on the same footprint. CAN 2 goes native on pads 29/30; U4 MCP2518FD and Y1 are removed.
> The table below is still the drawn S3 state; column "S31" gives the GPIO behind each pad after the swap.

## Pin assignment (as drawn)

| Signal | GPIO | Pad | S31 | Goes to | Note |
|---|---|---:|---|---|---|
| ESP-RESET | EN | 3 | EN | SW_RESET1, R7 10 k + C8 1 µF | |
| `TC FLT` | IO4 | 4 | IO2 | U5 MAX31856 nFAULT | open drain, enable internal pull-up |
| `ST_OUT1` | IO5 | 5 | IO3 | U19 BTS452 ST, R29 10 k pull-up | |
| `EN_OUT1` | IO6 | 6 | IO4 | U19 BTS452 IN, R54 100 k pull-down | LEDC-capable for PWM; glitches only low at power-up (switch stays off) |
| `buck_pg` | IO7 | 7 | IO5 | U13 LM5164 PGOOD, R21 10 k pull-up | |
| SPI.CS2 | IO15 | 8 | IO0 | U10 W25Q128 nCS, R47 10 k pull-up | no 32 kHz crystal fitted |
| SPI.CS3 | IO16 | 9 | IO1 | U5 MAX31856 nCS, R48 10 k pull-up | |
| I2C.SDA | IO17 | 10 | IO6 | U1, U2 TMP100, U7 MCP4725, U9 PCA9538, U15, U17, U20 INA226 | R16 2.49 k pull-up |
| I2C.SCL | IO18 | 11 | IO7 | same | R15 2.49 k pull-up |
| `f_eng_mcu` | IO8 | 12 | IO35 | U24 SN74LVC1G17 Y (engine-speed conditioner) | PCNT |
| ESP-USB_N / _P | IO19 / IO20 | 13 / 14 | IO33 / IO34 | J2 USB-C via R8 / R6 22 Ω | native USB (flash, console, JTAG) |
| `f_turbo_mcu` | IO9 | 17 | IO22 | U21 SN74LVC1G17 Y (turbo-speed conditioner), P2.4 | PCNT |
| SPI.MOSI | IO11 | 19 | IO24 | U4 MCP2518FD, U5, U8 ADC128S052, U10 | FSPID IO MUX pin |
| SPI.SCK | IO12 | 20 | IO25 | U4, U5, U8, U10 | FSPICLK IO MUX pin |
| SPI.MISO | IO13 | 21 | IO36 | U4, U5, U8, U10 | FSPIQ IO MUX pin |
| SPI.CS1 | IO14 | 22 | IO37 | U8 ADC128S052 nCS, R49 10 k pull-up | |
| CANtx | IO21 | 23 | IO38 | U3 TJA1051 TXD | glitch-free pin, no dominant bit at power-up |
| CANrx | IO47 | 24 | IO39 | U3 TJA1051 RXD | |
| WLED0 | IO48 | 25 | IO40 | D1 DI (WS2812B chain D1–D8) | RMT |
| ESP-BOOT0 | IO0 | 27 | IO61 | SW_BOOT1, R3 10 k pull-up | strapping, boot button |
| keepalive | IO35 | 28 | IO42 | R42 10 k → power hold (see power tree) | glitch-free |
| SPI.CS4 | IO36 | 29 | IO43 (CAN2 TX) | U4 MCP2518FD nCS, R58 10 k pull-up | CAN 2 ([DDD-010](decisions/DDD-010-second-can-variant.md)) |
| can2_nInt | IO37 | 30 | IO44 (CAN2 RX) | U4 MCP2518FD nINT, R57 10 k pull-up | CAN 2 |
| Mot.DIR | IO38 | 31 | IO45 | U6 DRV8874 PH/IN2 | glitch-free |
| Mot.nFAULT | IO39 | 32 | IO46 | U6 nFAULT, R17 10 k pull-up | |
| Mot.nSLEEP | IO40 | 33 | IO47 | U6 nSLEEP | glitch-free; DRV8874 pulls down internally |
| Mot.PWM | IO41 | 34 | IO54 | U6 EN/IN1 | glitch-free; LEDC/MCPWM |
| can2_clk | IO42 | 35 | IO55 (spare) | R14 22 Ω → U4 OSC1 | CAN 2, LEDC clock (20 MHz default); Y1 40 MHz osc is the alternative |
| RXD0 / TXD0 | IO44 / IO43 | 36 / 37 | U0RXD / U0TXD | P1 header | fallback console / programming |
| `TC_RDY` | IO2 | 38 | IO56 | U5 MAX31856 nDRDY | |
| `KL15_det` | IO1 | 39 | IO57 | R50 100 k / R51 33.2 k divider from KL15, D25 BAT54S clamp, C24 100 nF | ADC1_CH0 (or digital) |

Unused: IO10 (ADC1 spare), IO3, IO45, IO46 (strapping, leave unconnected). The S3 has no free glitch-free pin left.

DRV8874 IPROPI is read by the external ADC (`AIN8`), not by the ESP32.

## Pin rules (why it looks like this)

- Never use IO0 (boot), IO3 (JTAG strap), IO45/IO46 (must be low at boot), IO19/IO20 (USB),
  IO43/IO44 (UART0, toggles at boot).
- Analog on ESP pins only via **ADC1** (IO1, IO2, IO4–IO10); ADC2 does not work while Wi-Fi is on.
  All GPIO ports land on ADC1 pins.
- Outputs that must not twitch at power-up use the glitch-free pins IO21, IO35–IO42, IO47, IO48.
  IO1–IO17 glitch low for ~60 µs, IO18 low and high.
- IO35–IO37 are free on N16R2 (only octal-PSRAM variants use them).
- Full pad table: `analysis/esp32-s3-wroom-1-n16r2-io-table.md` (project files).

## Open points (doc ↔ file, per AGENTS.md §1)

1. ~~Turbo speed bypasses the conditioner~~ — resolved by 2026-12-27: IO9 = `f_turbo_mcu` = U21 74LVC1G17 Y.
2. ~~TCA9539 on a separate I²C net~~ — resolved by 2026-12-27: the PU-en expander is now U9 PCA9538 on the main I²C bus.
3. ~~WS2812B on 5 V with 3.3 V data (VIH = 0.7 × VDD) marginal~~ — closed 2026-12-26 by Luke: the WS2812B variant used accepts 3 V data minimum (as relayed in the project thread; datasheet not re-read here).
4. ~~`EN_OUT1` has no pull-down~~ — resolved by 2026-12-27: R54 100 k to GND.
5. ~~keepalive pin missing from this table~~ — resolved 2026-12-27.

## ESP32-S31-WROOM-1 on the same footprint

Now the rev A module per [DDD-011](decisions/DDD-011-esp32-s31-module.md); footprint check in [DDD-010](decisions/DDD-010-second-can-variant.md), "Rev B candidate". The S31-WROOM-1 has the same 18 × 25.5 mm
outline, pads 1–40 and EPAD as the S3-WROOM-1; only the GPIO numbers behind each pad change (firmware remap).

## Files

- `MCU.SchDoc`
- `MCU.Harness`

## Backlinks

- [Documentation Hub](Main.md)
- [Motor Driver](Motor-Driver.md)
- [Turbo Speed](Turbospeed.md)
