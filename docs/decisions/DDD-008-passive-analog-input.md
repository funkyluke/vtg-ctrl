# DDD-008 — Analog inputs: passive universal channel + oversampling (replaces the active LPF)

- Date / authoring session: 2026-11-08, Claude project thread "Simplify analog input filter"
- Status: **Decided** (user: "sounds good. do it", 2026-11-08). Values calculated, not simulated or built.
  Implemented in `LPF.SchDoc` / `ADC.SchDoc` (passive channels, REF5050, PCA9538) as of 2026-12-22; checked 2026-12-25.
- Supersedes: [DDD-001 — ADC LPF](DDD-001-adc-lpf.md)
- Related: [DDD-009 — 6.5 V pre-regulator power tree](DDD-009-power-tree-6v5-prereg.md),
  [DDD-007 — LM5164 buck](DDD-007-lm5164-5v4-buck.md) (5.000 V ADC reference)

## Change

The 3rd-order active anti-alias filter (RC + unity-gain Sallen-Key + AD8552 follower per
channel) is replaced by a **passive "universal" input channel**: ESD cap, selectable weak pull,
series R, Schottky clamp, second series R and a charge-reservoir cap at the ADC pin. The 200 Hz-class
band limiting moves into firmware (oversampling + digital filter).

## Why

- The inputs are slow engine sensors: **MAP, TPS, temperatures (NTC), VTG position**. Production
  ECUs filter these with a passive RC and oversampling. Op-amp buffers are only used for
  high-impedance or special sources (knock, lambda, thermocouple, current sense).
- The large cap at the ADC pin (330 nF ≫ ~30 pF SAR sample cap) supplies the track-and-hold charge.
  That removes the time-varying-load problem that drove the follower in DDD-001.
- With the ADC sampling far above the signal band, only content that folds back into
  the passband needs analog suppression. A 1st-order RC plus a digital filter handles that.
- With the 5.000 V reference on ADC VA (DDD-007/009), 0–5 V sensors connect **without dividers**,
  and sensors powered from the TPS7B4253 trackers are **ratiometric**.
- BOM: per channel, 6 filter passives + ½ AD8552 become ~5 small parts with common values.
  All four AD8552 are gone, which also lifts the 5.5 V op-amp limit on the pre-regulator (see DDD-009).

## Values / parameters

### Universal channel (all of MAP, TPS, VTG position, NTC)

`connector → C_ESD to GND → [R_PD to GND | R_PU to SENS_5V] → R1 → node K (D1 clamp) → R2 → C_ADC to GND → ADC pin`

| Ref | Value | Notes |
|-----|-------|-------|
| C_ESD | **10 nF 50 V X7R** 0603, at the connector | ESD (ISO 10605) / BCI bypass |
| R_PD | **442 kΩ 1 %** to GND (was 100 kΩ; changed 2026-12-25, same value as LM5164 RFB1 R19 to share a BOM line) | Default on every channel (Q3 off → pull-down). Weaker load on sensors. Open input reads I_leak × (R_PD + R1): BAT54S ≈ 0.3 µA at 5 V / 85 °C → ≈ 0.13 V, below the 0.25 V DTC threshold |
| R_PU | **100 kΩ 1 %** to tracker 5 V (`SENS_5V`) | Fit for signals where open-wire → high is the safe direction (**MAP**: reads overboost → loop opens vanes). Fit **one** of R_PD / R_PU per channel |
| R1 | **4.7 kΩ 1 %, 0805** (≥ 0.125 W) | Fault current limit. 24 V short: (24 − 5.3)/4.7 k ≈ 4 mA, ≈ 75 mW |
| D1 | **BAT54S** (SOT-23) | Clamps node K to −0.3 V … clamp rail + 0.3 V. **Clamp rail = the TPS7B4253 rail that feeds CAN, with a 470 Ω bleeder** (see DDD-009). Never clamp to the REF5050 output. Kept after review 2026-12-25: leakage is fine to 85 °C (board limit set by the ESP32-S3 module); above ≈ 100 °C it breaks open-wire detection. BAS70-04 checked and rejected (worse) |
| R2 | **1 kΩ 1 %** | Isolates the ADC ESD diodes from node K. Residual injection into VA ≪ 1 mA |
| C_ADC | **330 nF X7R ≥ 16 V** 0603, at the ADC pin | Charge reservoir + filter cap |

- Filter: source resistance seen by C_ADC ≈ (R1 + R2) ∥ 100 k ≈ **5.4 kΩ** → **fc ≈ 89 Hz**
  (phase lag ≈ 6° at 10 Hz).
- **VTG position:** choose R_PD vs R_PU so that an open wire reads "vanes closed / max boost",
  which makes the loop open the vanes. This depends on the sensor's mapping.
- Check each sensor datasheet for its allowed load direction and minimum load (often ≥ 50–100 kΩ).

### NTC channels (CLT, IAT, …)

- Add **R_NTC = 2.49 kΩ 1 %** pull-up from the connector side to `SENS_5V` (ratiometric). The NTC curve
  goes in a lookup table, including the loading of R_PD/R1/R2.
- **Optional switchable pull-up** (software-configurable channels):
  `SENS_5V → P-FET source (DMG2305UX or ½ dual SOT-363) → drain → R_NTC → signal`. Gate: 100 kΩ to `SENS_5V`
  and one **PCA9538** pin (U9, 8-bit, 5 V-tolerant I/O up to 5.5 V; changed from TCA9535 2026-12-25 because the number of switchable inputs dropped to 5, so P5–P7 are spare and unconnected: **firmware configures P5–P7 as outputs, driven low**, right after reset). As built, the gate pull-up R38 and the P-FET source go to the `5V` (CAN tracker) rail, not `SENS_5V`; both track the 5.000 V reference, so the NTC stays ratiometric within ±6 mV. Firmware sets the output latch to 0 once and toggles **only
  the direction register** (output = FET on, input = off). Never drive the pin high. Pull-ups default
  **off** at power-up. Protection is unchanged vs. a fixed pull-up: the expander only sees the gate.
- Diagnostic: reading with pull-up on vs. off separates an open NTC from a short to supply, and shows whether a
  0–5 V sensor is present.

### Fault cases

| Fault | Result |
|-------|--------|
| Signal shorted to 16 V / 24 V | ≈ 2.3 / 4 mA through R1 into the clamp rail. Node K ≈ 5.3 V. ADC pin ≈ VA + ≤ 0.3 V via R2 |
| Signal shorted to GND / −1 V ground offset | D1 clamps node K at ≈ −0.3 V |
| Open signal | R_PD → ≈ 0 V (≤ 0.15 V at 85 °C) or R_PU → 5 V, outside the 0.25–4.75 V window → firmware DTC. Robust check: switch the 2.49 kΩ pull-up (Q3) on; an open input jumps to ≈ 5 V, a driven sensor barely moves |
| Short-to-battery on an NTC line | Additional ≈ (V − 5)/2.49 k into `SENS_5V` (≈ 7.6 mA at 24 V) via R_NTC / P-FET body diode. The trackers can only source, so the sensor load on that rail should exceed this, or the sensor rail rises during the fault (flagged) |

### Sampling plan (firmware)

- ADC128S052: **2 kHz per channel** (16 kSPS per ADC, trivial over SPI).
- **16-sample boxcar → 125 Hz** output rate, then a per-signal IIR filter:
  MAP / VTG position ≈ 50 Hz, TPS 20–50 Hz, temperatures 1–5 Hz.
- Analog suppression where aliases land in the passband (≈ 1.9 kHz): ≈ **27 dB** from the RC.
  Alternator ripple (PP-05, kHz to tens of kHz) is attenuated 30–50 dB.
- **Kickback error:** ≈ R·C_sample·f_ch·ΔV = 5.4 k × 30 pF × 2 kHz ≈ 3 × 10⁻⁴ of the step from the previous
  channel → **≈ 1.3 LSB worst case** (full-scale step). Optionally discard the first conversion after a mux
  change, or order channels so neighbours have similar levels.
- Range checks: separate "out of range low" and "out of range high" DTCs per channel.
  Loss of sensor supply → output collapses low. Loss of sensor ground → output rises high.

### Spare input

`ADCIN15` (or any spare): monitor the `SENS_5V` tracker through a 10 k / 10 k divider. This detects a sensor-supply
short to GND or to battery. It isn't needed for ratiometric correction.

## Comparison (computed; DDD-001 values match the LTspice result)

| | 500 Hz | 1.8 kHz | 4.8 kHz | 25 kHz |
|---|---|---|---|---|
| DDD-001 RC + Sallen-Key | −17 dB | −45 dB | −70 dB | −112 dB |
| Single RC, fc ≈ 89 Hz (this) | −15 dB | −26 dB | −35 dB | −49 dB |

## Open / verify

- ADC128S052 sample-cap value (≈ 30 pF taken from DDD-001) and input-current abs-max: confirm in the datasheet.
- Update `ADC.SchDoc` (REF5040 → REF5050, `REF4096` net) and replace `LPF.SchDoc` channels (user, in Altium).
- Per-sensor pull direction and minimum load from the actual MAP / TPS / VTG-position sensor datasheets.
- `LPF.asc` stays as the record of DDD-001. It no longer describes the board.

## Backlinks

- [Analog Input / ADC](../Analog-ADC.md)
- [Documentation Hub](../Main.md)
