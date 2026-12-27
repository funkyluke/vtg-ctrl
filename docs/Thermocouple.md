# Thermocouple Interface (MAX31856)

> Draft — one EGT channel. Part re-confirmed by the user 2026-10-18 (briefly replaced by
> MCP9601, reverted because the MCP9601 inputs are only 6 V abs max). Schematic not cross-checked.

## Role

One exhaust-gas-temperature (EGT) channel, insulated-junction type-K probe (assumed):
cold-junction-compensated thermocouple acquisition via **MAX31856** on SPI.

## Why MAX31856 (vs MCP9601)

| | MAX31856 | MCP9601 |
|---|---|---|
| Short to 16–18 V | survives on its own (±45 V input protection) | needs series R + clamp (6 V abs max) |
| Extra error | none | ~0.7–1.5 % gain from protection resistors |
| Bus | SPI (CS already in `MCU.Harness`) | I²C, 100 kHz max |
| Package | TSSOP-14 | 20-lead MQFN 5×5 |
| Price | ~2× | lower |

## Input protection / filtering (proposal)

- No series resistor or clamp needed for short to battery/GND (±45 V inputs).
- Connector ESD (ISO 10605): **Nexperia PESD2CANFD24V-U** (24 V standoff, chosen by the user), standoff
  ≥ 18–24 V (board-wide connector-ESD rule, being redefined by the user).
- EMI filter close to the IC: differential cap across T+/T− plus small matched C0G
  caps from each line to GND; optional ferrite beads in series.
- Filter capacitance lengthens the open-circuit test: pick the matching OCFAULT
  detection mode in firmware.
- IC close to the connector so the cold junction tracks the connector pins.

## MCU interface (as drawn 2026-12-28)

- SPI: CS = SPI.CS3 (S31 IO1, pad 9, R48 10 k pull-up), shared MOSI/SCK/MISO.
- **FAULT (pin 13) and DRDY (pin 7) are unconnected** ([DDD-012](decisions/DDD-012-pu-en-direct-drive.md),
  Luke 2026-12-27). Firmware polls at the conversion rate (auto-conversion ≈ 100 ms) and burst-reads the
  linearized temperature together with the fault status register (0x0F) in one CS-low transfer; a set SR bit
  invalidates the reading. Not yet checked against the MAX31856 datasheet (download failed 2026-12-28).

## Files

- `TC-IF.SchDoc` (current sheet; `Max31856.SchDoc` exists only in Altium history)

## Backlinks

- [Documentation Hub](Main.md)
