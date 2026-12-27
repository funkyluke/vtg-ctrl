# DDD-012 — PU-en switches driven directly from the S31; PCA9538 and MAX31856 FAULT/DRDY lines dropped

- Date / authoring session: 2026-12-27 (decision, Luke, project thread "VTG-Ctrl holiday ship plan"); drawn and
  checked 2026-12-28 (netlist + PcbDoc read back with altium-monkey on copies)
- Change:
  - **U9 PCA9538** I²C expander removed, with R13 (RESET pull-up) and its decoupling cap.
  - The five pull-up enables `PU_EN0…4` now come straight from ESP32-S31 GPIOs through **pre-biased NPN drivers
    Q4, Q5, Q6 (Nexperia PUMH11, dual, SOT-363)** to the P-FET gates (`EN_PU0…4` → Q3.1…Q3.5 gate, R38.x 100 k to 5V).
  - **MAX31856 `TC FLT` (nFAULT) and `TC_RDY` (nDRDY) no longer go to the MCU**; U5 pins 13 and 7 are unconnected.
    Faults are read from the fault status register over SPI.
- Why:
  - The S31 has enough free pads once CAN 2 is native (DDD-011): the four spares IO20, IO21, IO23, IO55 plus the
    freed TC_RDY pad (IO56) cover the five PU-en lines, so the expander (one I²C device, one extra part) can go.
  - The PU-en gates sit at 5 V (P-FET source on 5V), so the 3.3 V ESP pins cannot drive them directly (S31 VIH max
    = VDD + 0.3 V, datasheet v0.6 Table 5-4) and a series resistor cannot switch the P-FET fully on and off. A
    pre-biased NPN per channel pulls the gate low and is off while the ESP pin floats.
  - Every fault the MAX31856 FAULT pin reports is also in its fault status register (SR), so the pin is redundant;
    the read sequence below gives coherent data without DRDY.
- Status: **Decided**, drawn (schematic + PCB after ECO, 2026-12-28).

## As drawn

| Channel | ESP pad | S31 GPIO | Driver (PUMH11 pins: in → out) | Gate net | P-FET / pull-up |
|---|---:|---|---|---|---|
| 0 | 15 | GPIO20 | Q4 TR1: pin 2 → pin 6 | EN_PU0 | Q3.1, R38.1 |
| 1 | 16 | GPIO21 | Q4 TR2: pin 5 → pin 3 | EN_PU1 | Q3.2, R38.2 |
| 2 | 18 | GPIO23 | Q5 TR1: pin 2 → pin 6 | EN_PU2 | Q3.3, R38.3 |
| 3 | 35 | GPIO55 | Q5 TR2: pin 5 → pin 3 | EN_PU3 | Q3.4, R38.4 |
| 4 | 38 | GPIO56 | Q6 TR1: pin 2 → pin 6 | EN_PU4 | Q3.5, R38.5 |

- Emitters (pins 1, 4) to GND. Q6 TR2 (pins 3/4/5) unused; its internal base–emitter resistor keeps it off.
- The repeat-sheet connection EN_PU0…4 → Q3.x gate was verified on the PcbDoc pad nets (the schematic export does
  not resolve repeat channels).
- **Spare:** pad 4 (GPIO2) → TP1. Pad 26 (GPIO60, strap) stays open.

## Firmware

- **Polarity is inverted compared with the PCA9538:** ESP pin **high = pull-up on**, low = off.
- Reset default: the GPIOs are high-Z with no pull at reset; the PUMH11's internal 10 k / 10 k bias keeps every NPN
  off, R38 holds the gates at 5 V, so **all pull-ups are off** until firmware drives a pin high.
- MAX31856 without FAULT/DRDY (from memory; the MAX31856 datasheet could not be downloaded on 2026-12-28 —
  check against it):
  - Poll at the conversion rate (auto-conversion ≈ 100 ms at the 60 Hz filter, a little slower at 50 Hz).
  - Read the result and fault status in **one burst** with CS held low (e.g. 0x0C–0x0F: linearized TC temperature
    + SR). Polling at a random time can land on a register update; read twice and compare, or time reads to the
    conversion period, to rule out a value torn across two conversions.
  - Discard a reading if any SR bit is set (open TC, range, OV/UV, thresholds); use comparator fault mode, or clear
    a latched SR with FAULTCLR in CR0 in interrupt mode.

## Backlinks

- [Documentation Hub](../Main.md)
- [DDD-011 — S31 module](DDD-011-esp32-s31-module.md)
- [MCU](../MCU.md), [Analog / ADC](../Analog-ADC.md), [Thermocouple](../Thermocouple.md)
