# DDD-009 — Power tree: 6.5 V pre-regulator → REF5050 + TPS7B4253 trackers + LM1117-Q1 3.3 V

- Date / authoring session: 2026-11-08, Claude project thread "Simplify analog input filter"
- Status: **Decided** (user: "sounds good. do it", 2026-11-08). Values calculated, not simulated or built.
  `PSU_5V.SchDoc` not touched.
- Amends: [DDD-007 — LM5164 buck](DDD-007-lm5164-5v4-buck.md). Output **5.4 V → 6.5 V**, new FB / RON / ripple-injection / EN values below.
  The topology, IC, inductor and caps from DDD-007 stay.
- Related: [DDD-008 — passive analog inputs](DDD-008-passive-analog-input.md), [DDD-006 — ESP32-S3-WROOM-1](DDD-006-mcu-esp32-s3-wroom-1-n16r2.md)

## Change

```
VBAT_P ─ LM5164 buck ─ PRE_6V5 (6.5 V)
                          ├─ REF5050 ─ 5.000 V: ADC128S052 VA (both) + TPS7B4253 ADJ pins
                          ├─ TPS7B4253 (tracks 5.000 V) ─ SENS_5V: off-board sensor supply, NTC pull-ups, R_PU
                          ├─ TPS7B4253 (tracks 5.000 V) ─ CAN_5V: TJA1051-class CAN + BAT54S clamp rail + 470 Ω bleeder
                          └─ LM1117-Q1 (DPAK, 3.3 V fixed) ─ 3V3: ESP32-S3-WROOM-1, ADC VD, PCA9538, logic
```

This is the standard automotive ECU structure: a buck pre-regulator around 6 V, followed by LDOs for the MCU,
CAN and the reference, plus protected trackers for off-board sensor supplies. Infineon TLF35584 (≈ 5.8 V pre-reg)
and TI TPS65381 (≈ 6 V pre-reg) use the same arrangement.

## Why

- **TPS7B4253 headroom:** ±4 mV tracking is specified only for **VADJ < VIN − 1 V**, so VIN ≥ 6.0 V.
  At 5.4 V (DDD-007) the trackers sat in dropout. 6.5 V −1.5 % = 6.40 V leaves 0.4 V margin.
- **REF5050:** load regulation is specified at VIN = VOUT + 0.75 V (5.75 V). 6.5 V meets it.
- The 5.5 V ceiling in DDD-007 came from the LPF op-amps (gone with DDD-008) and CAN (now on its own tracker).
- TPS7B4253 trackers survive short-to-battery (OUT rated −1 … 45 V, reverse-current blocking), but they **cannot sink**.
  The BAT54S clamp therefore needs a rail that always has a load. `CAN_5V` + 470 Ω bleeder (≈ 10.6 mA, 53 mW) absorbs
  ≈ 2 shorted inputs at 24 V without rising. **Never route clamp or pull-up current to the REF5050** (VOUT abs max 5.5 V,
  no protection; ±10 mA rated sink/source).
- **3.3 V regulator: LM1117-Q1** (TI, AEC-Q100 Grade 1, 1 A, VIN ≤ 18 V, **stable with ≥ 1 µF ceramic**, DPAK / SOT-223,
  standard 1117 footprint). Order the exact `-Q1` part. The generic LM1117 / AMS1117 are the old ESR-sensitive design.
  - Rejected: TPS7B4253 as the 3.3 V source (301 mA min current limit, below the ESP32 ≥ 0.5 A requirement).
    NCV1117 (needs output ESR 33 mΩ–2.2 Ω; MLCC decoupling falls below that). TLV767-Q1 (package too small).
    TLV761 (catalog grade only, foldback limit). TPS73733 (VIN ≤ 5.5 V). TPSM861253 (QFN module, 1.4 MHz in the AM band, catalog).
    Second LM5164 at 3.3 V (works, but its 6 V minimum VIN removes the cranking advantage it was proposed for).

## Values / parameters

### LM5164 at 6.5 V (replaces the DDD-007 FB / RON / ripple / EN values)

| Ref | Value | Basis |
|-----|-------|-------|
| RFB1 (VOUT→FB) | **442 kΩ 1 %** | VOUT = 1.2 × (1 + 442/100) = **6.50 V** |
| RFB2 (FB→GND) | **100 kΩ 1 %** | unchanged |
| RON (R24) | **40.2 kΩ 1 %** (schematic changed from 33.2 kΩ, 2026-12-25) | fSW = 6.5 × 2500 / 40.2 ≈ **404 kHz** (stays below the AM band). tON ≈ 1.15 µs @ 14 V, 0.41 µs @ 40 V |
| L | **22 µH** (unchanged) | ΔIL ≈ 0.39 A @ 14 V, 0.51 A @ 22 V |
| COUT | **2 × 22 µF 25 V X7R 1206** (unchanged) | check DC-bias derating at 6.5 V |
| RA / CA / CB (Type 3 ripple injection) | **274 kΩ 1 % / 1 nF 50 V X7R / 100 pF C0G** (2026-12-25; same value as R23. TI calculator gave 432 kΩ but sizes at nominal VIN) | RA·CA = 274 µs. FB ripple ≈ (VIN − VOUT)·tON/(RA·CA): **≈ 11 mV @ 8 V, 32 mV @ 14 V, 42 mV @ 22 V** (target ≥ 12 mV at min VIN; 11 mV accepted). CA ≥ 10/(fSW·RFB1∥RFB2) = 304 pF ✓. CB ≥ 75 µs/(3·RFB1) = 57 pF ✓. Bench check: VIN 7–9 V at 0.2 A and 0.75 A, look for jitter |
| EN/UVLO | RUV1 1 MΩ, **RUV2 274 kΩ** (schematic R23, kept 2026-12-25; was 301 kΩ here) | Assuming EN 1.5 V rising / 1.4 V falling: **on ≈ 7.0 V / off ≈ 6.5 V** |

Load budget on PRE_6V5: 3.3 V ≤ 0.6 A peak (ESP32 Wi-Fi TX) + 5 V rails ≈ 0.1–0.15 A → ≈ 0.75 A peak, within 1 A.

### Downstream

| Rail | Part | Notes |
|------|------|-------|
| 5.000 V ref | REF5050 | Loads: ADC VA ×2, TPS7B ADJ pins. Optional 4.7 kΩ bleeder (≈ 1 mA) so the reference always sources. Ferrite / ~4.7 Ω + 1 µF ahead of it (DDD-007 open point) |
| SENS_5V | TPS7B4253, FB = OUT | Off-board sensors, NTC pull-ups. Dissipation (6.5 − 5) × I, small |
| CAN_5V | TPS7B4253, FB = OUT | TJA1051-class CAN, BAT54S clamp rail, 470 Ω bleeder |
| 3V3 | **LM1117-Q1, DPAK** | (6.5 − 3.3) V × 150 mA avg ≈ 0.5 W → +34 °C at 67 °C/W (SOT-223: +48 °C at 95 °C/W). Wi-Fi peaks last ms, so thermal mass covers them. DPAK preferred under the hood |

### TPS7B4253 thermal margin (85 °C ambient)

Basis: VIN 6.6 V worst case (6.5 V + 1.5 %), VOUT 5.0 V → 1.6 V across the part. θJA 42.6–45.9 °C/W (datasheet, JEDEC board,
HSOIC-8 / HTSSOP-20). Plan with 60–70 °C/W on the real 2-layer board. TJ max 150 °C, TSD 175 °C (15 °C hysteresis).

| Load | P | TJ @ 46 °C/W | TJ @ 70 °C/W |
|------|---|---|---|
| 50 mA (SENS_5V estimate) | 80 mW | 89 °C | 91 °C |
| 100 mA (CAN_5V estimate) | 160 mW | 92 °C | 96 °C |
| 200 mA | 320 mW | 100 °C | 107 °C |
| 300 mA (≈ I_lim min) | 480 mW | 107 °C | 119 °C |

- The current limit binds before thermals do (I_lim 301 mA min / 450 typ / 520 max). Design rule: **≤ 200–250 mA continuous per tracker**
  (dropout is specified at 200 mA: 320 mV typ / 520 mV max).
- Estimated loads: SENS_5V ≈ 50 mA (3–4 sensors × ~10 mA + NTC pull-ups ~2 mA each). CAN_5V ≈ 85–100 mA (TJA1051 dominant
  50–70 mA + 10.6 mA bleeder + clamp current).
- Fault: off-board supply shorted to GND → up to 6.6 V × 0.52 A ≈ 3.4 W → thermal-shutdown cycling (by design). Give the PowerPAD
  real copper and keep it away from the REF5050. A short to battery switches the tracker off (no dissipation).

## Cranking (PP-09) — what this tree does and doesn't do

- The **LM5164 needs VIN ≥ 6 V** (TI: 6–100 V; runs at up to 99 % duty during dips). Below that, the whole tree drops out.
  An EN UVLO below ~6 V doesn't help.
- Level I (8 V): all rails stay up (the buck output follows the input once VIN < ≈ 6.6 V).
- Between ≈ 6.6 V and 6.0 V at VBAT_P: 3.3 V stays up, and the 5 V rails sag (sensor readings invalid → firmware holds the last value).
- **Level II/III (4.5 / 3 V): board resets.** Requirement: clean reset and restart (ESP32 brown-out + EN RC per DDD-006),
  i.e. functional class C. Riding through level II would need a different pre-regulator with VIN min ≈ 3.5–4 V, or hold-up energy.
  Open point.

## Open / verify

- Check every LM5164 equation and the EN thresholds against the datasheet (Rev. D) or the TI calculator in `docs/`.
- LM5164 internal VIN UVLO thresholds (not on TI's product page).
- Sequencing: ADC128S052 requires VD (3.3 V) ≤ VA + 0.3 V, but the LM1117-Q1 may rise before the REF5050. Options: a slower 3.3 V
  soft-start (output cap), or supplying ADC VD from a small 3.3 V tracker referenced to the 5.000 V reference. Also check
  the ESP32 SPI lines driving the ADC before VA is up.
- TPS7B4253 IN feed: from PRE_6V5 (this page). Confirm in `PSU_5V.SchDoc`.
- PP-09 level II ride-through: accept class C, or choose another pre-regulator.

## Amendment 2026-12-25 — TPS7B4260-Q1 instead of TPS7B4253-Q1

The schematic uses **TPS7B4260QDDARQ1** (U14, U16, U18) for availability. Checked against the datasheet (SBVS444B, June 2025):

| Parameter | TPS7B4253 (above) | TPS7B4260 | Effect |
|---|---|---|---|
| Tracking tolerance | ±4 mV for VIN ≥ VADJ + 1 V | **±6 mV for VIN ≥ VOUT + 1.2 V** | Needs VIN ≥ 6.2 V. PRE_6V5 min 6.40 V leaves **0.2 V** margin (was 0.4 V). Still holds; don't lower the buck output |
| Dropout @ 200 mA | 320 typ / 520 max mV | 330 typ / 665 max mV | Only matters during cranking |
| Current limit | 301 / 450 / 520 mA | 320 / 460 / 530 mA | Same; ≤ 200–250 mA continuous rule unchanged |
| OUT abs max | −1 … 45 V | −5 … 45 V | Short to battery still survived; better on negative side |
| Reverse current | blocked | 0.6 µA max (VIN 0 V, VOUT 32 V) | Same behaviour |
| RθJA | 42.6–45.9 °C/W | 48 °C/W (DDA) | Thermal table above shifts ≤ +1 °C; 300 mA at 85 °C ≈ 108 °C TJ |
| COUT | — | 1–100 µF, ESR 1 mΩ–2 Ω, ≥ 0.5 µF effective | MLCC fine |
| ADJ/EN current | — | 1.2 µA | Negligible load on the REF5050 |

Result: the DDD-009 assumptions still hold. Tracking margin is the one that got tighter. ±6 mV on a 5.000 V sensor supply is ≈ 0.12 % (≈ 5 LSB at 12 bit) of ratiometric error between sensor supply and ADC reference.

## Firmware note (2026-12-25)

- INA226 U15 / U17: IN+ (pin 10) is on the connector side (`5VS1` / `5VS2`), IN− (pin 9) on the tracker side (`5V_S1` / `5V_S2`).
  Kept that way for schematic clarity, so **sensor-supply current reads negative: invert the sign in firmware.**
- Tracker FB is taken before the 0.1 Ω shunt: the connector sits ≈ I × 0.1 Ω below 5.000 V (≈ 5 mV at 50 mA).

## Backlinks

- [Power & Protection](../Power-Protection.md)
- [Documentation Hub](../Main.md)
