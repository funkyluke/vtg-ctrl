# DDD-007 — 5.4 V pre-regulator: LM5164 buck from VBAT_P

- Date / authoring session: 2026-10-18, requirements thread (Claude), values from LM5164 datasheet (SNVSB15) design procedure
- **Amended by [DDD-009](DDD-009-power-tree-6v5-prereg.md) (2026-11-08):** output raised to **6.5 V** (RFB1 442 k, RON 40.2 k,
  RA 249 k, RUV2 301 k). LPF op-amps removed (DDD-008), CAN moved to a TPS7B4253 tracker, 3.3 V = LM1117-Q1.
  The 5.4 V values below are kept for reference.
- Status: **Proposal** — values calculated, not simulated or built. Schematic (`PSU_5V.SchDoc`) not touched.
- Calculator: [`LM5164 Quickstart Calculator rev3.xlsm`](<../LM5164 Quickstart Calculator rev3.xlsm>) (TI, in docs/)

## Change

`PSU_5V` becomes a **5.4 V buck (TI LM5164DDAR, LCSC C477928)** fed from `VBAT_P`. The 5.4 V rail
feeds: 5.000 V reference (ADC VA, TPS7B4253 ADJ), LPF op-amps, CAN transceiver, and the 3.3 V LDO
(EN pin, ≥ 800 mA) for the ESP32-S3. Replaces the earlier 5.0 V + 4.096 V reference plan.

## Why

- 5.000 V reference on ADC128S052 VA → ratiometric 0–5 V sensors without input dividers;
  TPS7B4253 runs with FB = OUT (±4 mV tracking, no divider).
- 5.4 V (not 5.5 V): op-amps (AD8552/SGM8552) and TJA1051-class CAN are rated ≤ 5.5 V;
  REF5050-class needs ~0.2 V headroom.
- LM5164: 6–100 V in (fast ISO 7637 pulses before the OV cut-off reacts; PWR-08 ≥ 40 V rule),
  1 A synchronous, HSOIC-8 (hand-solderable), no catch diode. 0.6 A worst-case load.
- Rejected: LMR36015 (VQFN, too small), TPS62933 (30 V), 5 V SIP modules (fixed 5.0 V, ≤ 36 V in),
  Recom R-78K6.5-0.5 (0.5 A, 36 V, 6.5 V too high for op-amps/CAN).

## Values / parameters

Design point: VIN 8–16 V regulated (6 V min operating, 22 V max after OV cut-off, survives 100 V),
VOUT 5.38 V, IOUT 1 A, fSW ≈ 405 kHz (below the AM band).

| Ref | Value | Basis |
|-----|-------|-------|
| U1 | LM5164DDAR (HSOIC-8, EP to GND plane) | — |
| RFB1 (VOUT→FB) | **348 kΩ 1 %** | VREF 1.2 V; RFB1 100 k–1 M recommended |
| RFB2 (FB→GND) | **100 kΩ 1 %** | VOUT = 1.2 × (1 + 348/100) = **5.376 V** (±1.5 % VREF → 5.30–5.46 V) |
| RON | **33.2 kΩ 1 %** | fSW = VOUT × 2500 / RON = 405 kHz; tON 2.2 µs @ 6 V … 0.33 µs @ 40 V (> 50 ns min) |
| L | **22 µH, Isat ≥ 2 A, Irms ≥ 1.2 A, shielded** | ΔIL 0.37 A @ 14 V, 0.46 A @ 22 V; Isat above 1.75 A max peak limit |
| COUT | **2 × 22 µF 25 V X7R 1206** | ≥ 5.2 µF needed for 0.5 % ripple; 2× covers DC-bias derating |
| CIN | **2 × 2.2 µF 100 V X7R (1210)** at VIN/GND pins | TI: ≥ 2.2 µF, 2× VIN rating |
| Input filter | ferrite/1–2 µH + 2.2 µF ≥ 50 V ahead of CIN, + bulk ≥ 50 V | CISPR 25 (no spread spectrum on COT) |
| CBST | **2.2 nF 50 V X7R** (BST–SW) | datasheet: 1.5–2.5 nF |
| Ripple injection (Type 3, ceramic COUT) | **RA 357 kΩ + CA 1 nF** from SW to VOUT; **CB 82 pF C0G** from RA/CA node to FB | CA ≥ 10/(fSW·RFB1∥RFB2) = 318 pF; FB ripple 12 mV @ 8 V, 23 mV @ 14 V, 28 mV @ 22 V (TI: 20 mV typ, ≥ 12 mV at min VIN); CB ≥ 75 µs/(3·RFB1) = 72 pF |
| EN/UVLO | RUV1 1 MΩ (VIN→EN), RUV2 332 kΩ (EN→GND) | on 6.0 V / off 5.6 V |
| PGOOD | 100 kΩ pull-up to 3.3 V (optional, to MCU) | open drain, ≤ 14 V |

Notes:
- FB ripple is only 12 mV at 8 V (TI minimum) and ~4 mV at 6 V: regulation below 8 V (cranking)
  may become jittery. Acceptable — rail only needs to stay above the 3.3 V LDO dropout.
- Internal current limit 1.25–1.75 A peak, 3 ms soft-start, TSD 175 °C.
- Layout: tight VIN–CIN–GND loop, small SW node, RA/CA close to SW, FB trace short and away from SW.

## Open / verify

- Check every equation against the datasheet PDF (extracted text had garbled formulas) or WEBENCH.
- Inductor part on LCSC (22 µH, ≥ 2 A, 6×6 mm class).
- Power-up order: 5.000 V reference must rise before the 3.3 V LDO (ADC VD ≤ VA + 0.3 V).

## Backlinks

- [Power & Protection](../Power-Protection.md)
- [Documentation Hub](../Main.md)
