# VTG-Ctrl — Documentation Hub

Landing page for design decisions and documentation for the **VTG-Ctrl** board
(Altium project, `VTG-Ctrl.PrjPcb`).

> **Start here.** Use the links below to jump to a subsystem's page. Each page is
> a stub for now and will gain design-decision notes, calculations, and rationale
> as the work progresses.

## Project Overview

- **Project:** VTG-Ctrl (VTC controller board)
- **Toolchain:** Altium Designer (`VTG-Ctrl.PrjPcb`)
- **Role in system:** TBD — document the board's place in the larger system here.

## Subsystems

| Page | Schematics | Status |
|------|-----------|--------|
| [MCU](MCU.md) | `MCU.SchDoc` | Stub |
| [Power & Protection](Power-Protection.md) | `Input Protection.SchDoc`, `PSU_5V.SchDoc`, `EFuse_5V.SchDoc`, `EFuse_12V.SchDoc` | Draft |
| [High-Side Switch](HSS.md) | `HSS.SchDoc` | Stub |
| [Motor Driver](Motor-Driver.md) | `DRV8874.SchDoc` | Draft |
| [Analog Input / ADC](Analog-ADC.md) | `ADC.SchDoc`, `LPF.SchDoc` | Stub |
| [Thermocouple Interface](Thermocouple.md) | `Max31856.SchDoc` | Stub |
| [DTM13](DTM13.md) | `DTM13.SchDoc` | Stub |
| [Turbo Speed](Turbospeed.md) | `Turbospeed.SchDoc` | Draft |

## Design Decisions Log

Individual decisions get their own pages under `decisions/`. Convention: one file
per decision, named `decisions/DDD-NNN-page.md`, linked from the relevant subsystem
page and from below.

- [DDD-001 — ADC LPF: values + RC-before-active topology](decisions/DDD-001-adc-lpf.md) — Superseded by DDD-008
- [DDD-002 — Turbo-speed input conditioning](decisions/DDD-002-turbospeed-input.md) — Decided
- [DDD-003 — DRV8874 VTG-actuator drive: endstop/stall detection via IPROPI](decisions/DDD-003-drv8874-vtg-actuator.md) — Superseded by DDD-004
- [DDD-004 — DRV8874 current limit: VREF via MCP4725 DAC, RIPROPI 1.2 kΩ, ITRIP above stall](decisions/DDD-004-drv8874-dac-vref-current-limit.md) — Decided
- [DDD-005 — 12 V supply protection concept (central input protection + DRV8874 VM)](decisions/DDD-005-12v-supply-protection.md) — Proposal
- [DDD-006 — MCU module: ESP32-S3-WROOM-1-N16R2 replaces M5Stack Stamp-S3A](decisions/DDD-006-mcu-esp32-s3-wroom-1-n16r2.md) — Decided, superseded for rev A by DDD-011
- [DDD-007 — 5.4 V pre-regulator: LM5164 buck from VBAT_P](decisions/DDD-007-lm5164-5v4-buck.md) — Proposal, amended by DDD-009
- [DDD-008 — Analog inputs: passive universal channel + oversampling](decisions/DDD-008-passive-analog-input.md) — Decided
- [DDD-009 — Power tree: 6.5 V pre-regulator → REF5050 + trackers + LM1117-Q1](decisions/DDD-009-power-tree-6v5-prereg.md) — Decided
- [DDD-010 — Second CAN bus as an assembly variant on the speed-input pins](decisions/DDD-010-second-can-variant.md) — Accepted; rev A CAN 2 implementation superseded by DDD-011 (MCP2518FD = fallback)
- [DDD-011 — Rev A module: ESP32-S31-WROOM-1 instead of ESP32-S3-WROOM-1](decisions/DDD-011-esp32-s31-module.md) — Decided, drawn 2026-12-28
- [DDD-012 — PU-en switches driven directly from the S31; PCA9538 and MAX31856 FAULT/DRDY lines dropped](decisions/DDD-012-pu-en-direct-drive.md) — Decided, drawn

## Coordination

- For agents/sessions working on this repo: read [AGENTS.md](../AGENTS.md) first
  (coordination contract, binary-file ownership, decision log, handoff ritual).

## Getting Started / Conventions

- Docs live in `docs/`, one markdown file per subsystem or decision.
- Cross-link pages freely (these are plain relative links).
- Mark stubs with `> Stub` and fill in as designs firm up.