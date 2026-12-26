# MCU

> Pinning read back from `MCU.SchDoc` on 2026-12-12 (saved 23:32 CET) with altium-monkey.
> Rationale: `drafts/MCU-pin-assignment.md` in the project files (proposal that this pinning follows).

## Role

Onboard processing for VTG-Ctrl: sensor inputs (turbo speed, thermocouple, external ADCs),
VTG actuator control (DRV8874), high-side switch, CAN, status LEDs.

Module: **ESP32-S3-WROOM-1-N16R2** (MOD1; ESP32-S3R2, 16 MB quad flash, 2 MB quad PSRAM,
PCB antenna). MOD1A = power, MOD1B = IO.

## Pin assignment (as drawn)

| Signal | GPIO | Pad | Goes to | Note |
|---|---|---:|---|---|
| ESP-BOOT0 | IO0 | 27 | SW_BOOT1, R3 10 k pull-up | strapping, boot button |
| GPIO1 port → `f_turbo` | IO2 | 38 | turbo-speed input | ADC1_CH1. **See open point 1** |
| GPIO2 port → `TC_RDY` | IO4 | 4 | U5 MAX31856 nDRDY | ADC1_CH3 |
| GPIO3 port → `TC FLT` | IO5 | 5 | U5 MAX31856 nFAULT | open drain, enable internal pull-up |
| GPIO4 port → `ST_OUT1` | IO6 | 6 | U19 BTS452 ST | R29 10 k to 3V3 |
| GPIO5 port → `EN_OUT1` | IO7 | 7 | U19 BTS452 IN | glitches only low at power-up (keeps switch off) |
| GPIO6 port → `buck_pg` | IO8 | 12 | U13 LM5164 PGOOD | R21 10 k to 3V3 |
| GPIO7 port | IO9 | 17 | — | spare, ADC1_CH8 |
| SPI.MOSI | IO11 | 19 | U8, U9 ADC128S052, U5 | FSPID IO MUX pin |
| SPI.SCK | IO12 | 20 | U8, U9, U5 | FSPICLK IO MUX pin |
| SPI.MISO | IO13 | 21 | U8, U9, U5 | FSPIQ IO MUX pin |
| SPI.CS1 | IO14 | 22 | U8 ADC128S052 | |
| SPI.CS2 | IO15 | 8 | U9 ADC128S052 | no 32 kHz crystal fitted |
| SPI.CS3 | IO16 | 9 | U5 MAX31856 | |
| I2C.SDA | IO17 | 10 | U1, U2 TMP100, U7 MCP4725, U15, U17, U20 INA226 | R16 2.49 k pull-up |
| I2C.SCL | IO18 | 11 | same | R15 2.49 k pull-up |
| ESP-USB_N / _P | IO19 / IO20 | 13 / 14 | J2 USB-C via R8 / R6 22 Ω | native USB (flash, console, JTAG) |
| CANtx | IO21 | 23 | U3 TJA1051 TXD | glitch-free pin, no dominant bit at power-up |
| CANrx | IO47 | 24 | U3 TJA1051 RXD | |
| WLED0 | IO48 | 25 | D1 DI (WS2812B chain D1–D8) | RMT |
| Mot.DIR | IO38 | 31 | U6 DRV8874 PH/IN2 | glitch-free |
| Mot.nFAULT | IO39 | 32 | U6 nFAULT | R17 10 k to 3V3 |
| Mot.nSLEEP | IO40 | 33 | U6 nSLEEP | glitch-free; DRV8874 pulls down internally |
| Mot.PWM | IO41 | 34 | U6 EN/IN1 | glitch-free; LEDC/MCPWM |
| RXD0 / TXD0 | IO44 / IO43 | 36 / 37 | P1 header | fallback console / programming |
| ESP-RESET | EN | 3 | SW_RESET1, R7 10 k + C8 | |
| keepalive | IO35 | 28 | net `keepalive` (power hold, see power tree) | row added 2026-12-27 from netlist |
| SPI.CS4 | IO36 | 29 | U4 MCP2518FD nCS, R58 10 k pull-up | CAN 2 ([DDD-010](decisions/DDD-010-second-can-variant.md)) |
| can2_nInt | IO37 | 30 | U4 MCP2518FD nINT, R57 10 k pull-up | CAN 2 |
| can2_clk | IO42 | 35 | R14 22 Ω → U4 OSC1 | CAN 2, LEDC clock (20 MHz default); Y1 40 MHz osc is the alternative |

Unused: IO1, IO10 (ADC1 spares),
IO3, IO45, IO46 (strapping, leave unconnected).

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

1. **Turbo speed bypasses the conditioner.** IO2 is on net `f_turbo` = DTM13 X1 pin 2.3 + D16,
   i.e. the raw sensor line. The Turbospeed sheet's output (U21 SN74LVC1G17 Y, `NetU21_4`)
   and its input (R30 pin 1) are not connected to anything. The GPIO1 port should carry the
   74LVC1G17 output instead (see [Turbospeed](Turbospeed.md)).
2. **TCA9539 (U12, ADC sheet) is on a separate `I2C.SDA/SCL` net** that does not join the main
   bus, so the PU-en expander is not reachable yet. (Parser result; confirm with an Altium compile.)
3. WS2812B on 5 V with 3.3 V data: VIH = 0.7 × VDD = 3.5 V, so the drive is marginal.
   A level shifter (e.g. 74AHCT1G125) would make it reliable.
4. `EN_OUT1` has no pull-down (only U19 IN and IO7 on the net). Add one (e.g. 10–47 k) so the BTS452 stays off while IO7 floats during boot.
5. ~~keepalive pin missing from this table~~ — resolved 2026-12-27: IO35 = `keepalive` in the netlist, row added.

## Files

- `MCU.SchDoc`
- `MCU.Harness`

## Backlinks

- [Documentation Hub](Main.md)
- [Motor Driver](Motor-Driver.md)
- [Turbo Speed](Turbospeed.md)
