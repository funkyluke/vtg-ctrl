# DDD-011 — Rev A module: ESP32-S31-WROOM-1 instead of ESP32-S3-WROOM-1

- Date / authoring session: 2026-12-27, Claude project thread "VTG-Ctrl holiday ship plan"
- Change: MOD1 **ESP32-S3-WROOM-1-N16R2 → ESP32-S31-WROOM-1-N16R16V** on the unchanged footprint; CAN 2 moves
  from the external MCP2518FD to the S31's second native CAN FD controller.
- Status: **Decided** (2026-12-27, Luke, decision card "Switch rev A to the S31"). **Drawn 2026-12-28** (schematic
  + PCB after ECO, checked by netlist/PcbDoc read-back). PU-en / PCA9538 / MAX31856 lines changed further by
  [DDD-012](DDD-012-pu-en-direct-drive.md).
- Supersedes: the rev A CAN 2 implementation in [DDD-010](DDD-010-second-can-variant.md) (MCP2518FD on SPI) and the
  module choice in [DDD-006](DDD-006-mcu-esp32-s3-wroom-1-n16r2.md). The S3 + MCP2518FD design (commit 329501b)
  stays the fallback if the S31 fails (availability, ESP-IDF, prototype tests).
- Related: [MCU](../MCU.md), [DDD-009 — power tree](DDD-009-power-tree-6v5-prereg.md)

## Why

- **Two native CAN FD controllers** (ISO 11898-1:2015, ISO and non-ISO FD). CAN 2 needs no SPI controller,
  no clock, no CS/INT lines: **U4 MCP2518FD and Y1 (40 MHz oscillator) go**, with R14, R57, R58, C64, C68.
- **Drop-in footprint:** the ESP32-S31-WROOM-1 has the same 18 × 25.5 mm outline, pads 1–40 and EPAD as the
  ESP32-S3-WROOM-1 (Fig. 11-1 of both module datasheets; details in DDD-010, "Rev B candidate: ESP32-S31-WROOM-1").
  Espressif markets it as "main pin compatible with ESP32-S3-WROOM-1". The routed PCB keeps its MOD1 footprint;
  only the GPIO numbers behind the pads change.
- Dual-core RISC-V up to 320 MHz, Wi-Fi 6, BT 5.4, −40…85 °C (same as the S3 module).
- **Flash/PSRAM use no module pads:** the flash sits on the chip's dedicated SPI flash pins and the 16 MB octal
  PSRAM is in-package and "not pinned out" (S31 datasheet v0.6, §2.6). Unlike the S3 with octal PSRAM (which
  takes IO35–IO37), every pad of the S31-WROOM-1 stays usable.

## Values / parameters

| Item | Value |
|---|---|
| Module | **ESP32-S31-WROOM-1-N16R16V** (16 MB quad flash, 16 MB octal PSRAM 1.8 V in-package, PCB antenna) |
| Footprint | unchanged `ESP32-S3-WROOM-1-Footprint-1`: pads 1–40 + EPAD 41 used; **inner pads 42–61 not connected** |
| Supply | 3.0–3.6 V, external supply ≥ 0.6 A recommended (module datasheet). LM1117-Q1 (1 A, DDD-009) is enough |
| CAN 1 | native controller, pads 23/24 (GPIO38 TX / GPIO39 RX) → U3 TJA1051 |
| CAN 2 | native controller, **pad 29 (GPIO43) TX / pad 30 (GPIO44) RX** → U12 TJA1051 |

## Schematic to-do (Luke) — done 2026-12-28

> As drawn: items 1–5, 7–9 done. MOD1 uses a copied footprint `ESP32-S31-WROOM-1` (pads 1–40 + EPAD at the S3
> positions, inner pads 42–61 added without net). SPICAN.SchDoc removed from the project; U12 + R55/R56/C65 on the
> MCU sheet. **Item 6 (variants) still open:** VTG lists Y1, C68 and eTurbo lists Y1, C68, C64 (Kind=0); Y1/C68 no
> longer exist, and C64 is now a different part (6V5 decoupling on the ADC sheet), so its Kind=0 entry is harmless
> but stale.

1. **MOD1:** new symbol/part ESP32-S31-WROOM-1-N16R16V, pin names per the S31-WROOM-1 datasheet Table 3-1,
   **pad numbers unchanged** (1–40, 41 EPAD). Inner pads 42–61 not in the footprint, or in the footprint but
   unconnected (no net).
2. **Remove** U4 (MCP2518FD), Y1, R14, R57, R58, C64, C68 and the nets SPI.CS4, can2_nInt, can2_clk, MCP-clkin.
3. **U12 TXD → pad 29** (GPIO43, CAN 2 TX), **U12 RXD → pad 30** (GPIO44, CAN 2 RX). No extra pull-up needed on
   TXD: the TJA1051 has an internal pull-up to VIO, so TXD is recessive while the pin is high-Z at reset.
4. **Pad 35** (old can2_clk) becomes spare (GPIO55).
5. **SPICAN sheet:** remove it and put U12 + R55/R56/C65 on the MCU sheet, or keep it as a CAN 2 transceiver sheet
   (Luke's choice).
6. **Variants** (state after "ERC Fixes", bbcba62): `VTG` keeps R61, R62, L2, P2, P1 DNP; the Y1 and C68 entries
   go. `eTurbo` reduces to R59, R60, L2 DNP; the Y1, C68 and C64 (Kind=0) entries go with the parts.
7. **Keep** the CS pull-ups R47 (CS2), R48 (CS3), R49 (CS1): pad 21 = GPIO36 is the S31's VDD_SPI strap and must
   be high or undriven at reset (hold ≥ 3 ms after EN), so no SPI slave may drive MISO then. **Never pull pad 21
   low.** See "VDD_SPI / flash voltage" below.
8. **Boot button** stays on pad 27 (GPIO61 = boot strap; pad 26 = GPIO60 stays unconnected, internal pull-up →
   button low = Joint Download mode, S31 datasheet Table 3-3).
9. **USB** stays on pads 13/14 (GPIO33/34 = USB Serial/JTAG D−/D+, same polarity as the S3).
10. **3V3 budget:** S31 + rest of 3V3 within the LM1117-Q1's 1 A; Espressif recommends ≥ 0.6 A for the module.
    Re-check the LM1117-Q1 dissipation in DDD-009 against the S31's average current once measured.

## Layout rule

**No untented vias or exposed copper under the inner pads 42–61** (a U around the EPAD: row 2.6 mm above the EPAD
centre, columns 2.6 mm left/right, about 6 × 5.2 mm overall), also after the GND pour. Today's PCB has nothing there.

## Firmware pin map (S31)

| Pad | Net | S31 GPIO | Function |
|---:|---|---|---|
| 3 | ESP-RESET | EN | |
| 4 | spare (TP1) | GPIO2 | |
| 5 | ST_OUT1 | GPIO3 | input |
| 6 | EN_OUT1 | GPIO4 | output / LEDC PWM |
| 7 | buck_pg | GPIO5 | input |
| 8 | SPI.CS2 (U10 W25Q128) | GPIO0 | SPI CS |
| 9 | SPI.CS3 (U5 MAX31856) | GPIO1 | SPI CS |
| 10 / 11 | I2C.SDA / SCL | GPIO6 / GPIO7 | I²C |
| 12 | f_eng_mcu | GPIO35 | PCNT |
| 13 / 14 | ESP-USB_N / _P | GPIO33 / GPIO34 | USB Serial/JTAG |
| 15 / 16 | PU_EN0 / PU_EN1 | GPIO20 / GPIO21 | outputs, DDD-012 (VDDPST_SD, keep 3.3 V) |
| 17 | f_turbo_mcu | GPIO22 | PCNT (VDDPST_SD domain, keep at 3.3 V) |
| 18 | PU_EN2 | GPIO23 | output, DDD-012 |
| 19 / 20 / 21 | SPI.MOSI / SCK / MISO | GPIO24 / GPIO25 / GPIO36 | GP-SPI via GPIO matrix (GPIO24/25 VDDPST_SD, keep 3.3 V) |
| 22 | SPI.CS1 (U8 ADC128S052) | GPIO37 | SPI CS (JTAG-source strap, ignored while eFuses unburnt) |
| 23 / 24 | CANtx / CANrx | GPIO38 / GPIO39 | CAN FD controller 1 |
| 25 | WLED0 | GPIO40 | RMT |
| 26 | — | GPIO60 | strap, leave open |
| 27 | ESP-BOOT0 | GPIO61 | boot strap / button |
| 28 | keepalive | GPIO42 | output |
| 29 / 30 | CAN2 TX / RX (U12) | GPIO43 / GPIO44 | CAN FD controller 2 |
| 31 / 32 / 33 | Mot.DIR / nFAULT / nSLEEP | GPIO45 / GPIO46 / GPIO47 | |
| 34 | Mot.PWM | GPIO54 | LEDC / MCPWM |
| 35 | PU_EN3 | GPIO55 | output, DDD-012 |
| 36 / 37 | RXD0 / TXD0 | GPIO59 / GPIO58 (UART0) | P1 header |
| 38 | PU_EN4 | GPIO56 | output, high = pull-up on (DDD-012) |
| 39 | KL15_det | GPIO57 | ADC2_CH3_P (ADC2 works with Wi-Fi on) |

GPIO54–57 carry JTAG names (MTDO/MTCK/MTDI/MTMS) but are plain GPIOs while JTAG runs over USB.

## Strapping and power-up state (ESP32-S31 datasheet v0.6, re-checked 2026-12-27)

**Strapping pins** (§3, Tables 3-1…3-7). Latched at chip reset; **hold time t_H ≥ 3 ms** after EN goes high, then
they become normal GPIOs.

| Strap | Pad | Our net | Default | Function | Our state |
|---|---:|---|---|---|---|
| GPIO61 | 27 | ESP-BOOT0 | weak pull-up (1) | boot mode with GPIO60: 1/x = SPI boot, 0/1 = Joint Download (USB-Serial-JTAG / USB-OTG / UART), 0/0 invalid | R3 10 k pull-up + SW_BOOT1 to GND ✓ |
| GPIO60 | 26 | — (NC) | weak pull-up (1) | boot mode (with GPIO61), UART0 ROM message printing | open → 1 ✓ (ROM log on TXD0 at boot, as on the S3) |
| GPIO36 | 21 | SPI.MISO | floating on the chip, **pulled up inside the module** | VDD_SPI voltage: 1 = 3.3 V, 0 = 1.8 V (unless EFUSE_PMU_FLASH_POWER_SEL_EN is burnt) | MISO undriven for ≥ 3 ms after EN because all CS lines have pull-ups (R47/R48/R49) ✓ |
| GPIO37 | 22 | SPI.CS1 | floating | JTAG source, **only if EFUSE_JTAG_SEL_ENABLE = 1** | ignored (eFuses unburnt); R49 pulls it high anyway ✓ |

**VDD_SPI / flash voltage.** The S31-WROOM-1 datasheet v0.5 does **not** state the flash voltage per ordering code
and does not define the "V" suffix: Table 6-10 lists flash specs for both 1.8 V and 3.3 V parts; only the PSRAM is
fixed at 1.8 V (in-package, Table 6-11). On the chip, GPIO36 high = 3.3 V VDD_SPI, low = 1.8 V, unless
EFUSE_PMU_FLASH_POWER_SEL_EN is burnt (then the eFuse decides). The module pulls IO36 up internally (Table 3-1,
note 2), which implies 3.3 V flash or a factory eFuse that overrides the strap. Either way pad 21 must be high or
undriven at reset: our board leaves it undriven (CS pull-ups R47/R48/R49 keep every SPI slave off MISO). The outer
pads are unaffected either way (VDDPST_3/4 = 3.3 V). **Verify on the first board** with `espefuse.py summary`
(FLASH_POWER_SEL bits) and confirm the flash voltage of the N16R16V with Espressif or the distributor.

**Power-up pin state** (Table 2-1, "At Reset / After Reset"): every GPIO we use as an output is **high-Z with no
internal pull** at reset and input-only (IE) after reset, until firmware configures it: GPIO2–5, GPIO22/24/25
(SDIO-domain pins, 3.3 V by default), GPIO35, GPIO38–40, GPIO42–47, GPIO54–57. Exceptions: GPIO33/34 (USB
pull-up, USB function on by default), GPIO60/61 (weak pull-up), GPIO58 = TXD0 (ROM log).

**Glitches:** the S31 datasheet v0.6 (and the TRM text) contains **no "IO pins with glitches" table**, unlike the
S3 datasheet (IO1–IO17 low for ~60 µs, IO18 low and high). The table above suggests no driven state at reset,
but "not listed" is not "verified". Our circuit does not rely on it: EN_OUT1 has R54 pull-down, CANtx / CAN2 TX
are held recessive by the TJA1051's internal TXD pull-up, the DRV8874 pulls nSLEEP, EN/IN1 and PH/IN2 down
internally, every SPI CS has a pull-up, and keepalive's level during reset is set by its external circuit
(R42), as on the S3. **Still scope these pins at power-up on the first board.**

**EN:** Espressif recommends an RC delay on EN of R = 10 k, C = 1 µF (module datasheet §9); ours is R7 10 k + C8 1 µF ✓.

## Risks / verification

- **Pre-release datasheets** (ESP32-S31-WROOM-1 v0.5, ESP32-S31 v0.6): re-check pinout and Table 3-1 against the
  current version before ordering.
- **CAN FD controllers not formally certified** (Espressif's own note).
- **ESP-IDF:** confirm the S31 support level in the ESP-IDF release used, especially the CAN FD driver for both
  controllers (not checked here).
- **Power-up behaviour:** no published glitch table, see "Strapping and power-up state"; measure keepalive (GPIO42),
  CANtx (GPIO38), CAN2 TX (GPIO43), EN_OUT1 (GPIO4) and the motor pins (GPIO45, 47, 54) on the first board.
- **Availability:** search snapshots 2026-12-27 showed DigiKey ≈ 2,400 pcs N16R16V in stock (≈ $8.43), Mouser on
  back-order (≈ 5 Jan 2027). Check live stock before ordering.
- **Fallback:** if any of the above fails, rev A goes back to the S3 + MCP2518FD (commit 329501b, DDD-010).

## Backlinks

- [Documentation Hub](../Main.md)
- [DDD-010 — Second CAN bus](DDD-010-second-can-variant.md)
- [MCU](../MCU.md)
