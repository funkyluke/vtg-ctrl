# Reading VTG-Ctrl Altium files with altium-monkey

Tested 2026-12-12 with `altium-monkey` 2026.11.26 (PyPI), Python 3.12, Linux container.
Read-only: every script works on a **copy** of the Altium files and never calls `save()`.

## Setup (container)

```sh
uv venv -p 3.12 /tmp/am/.venv && . /tmp/am/.venv/bin/activate
uv pip install altium-monkey cairosvg      # cairosvg only to turn SVG into PNG
apt-get install -y libegl1 libgl1          # needed by skia for some sheets' SVG
mkdir -p /tmp/vtg && cp /mnt/project-files/VTG-Ctrl/*.{SchDoc,PrjPcb,PcbDoc,Harness} /tmp/vtg/ && chmod a-w /tmp/vtg/*
```

## Scripts (run with `python -I`)

| Script | Does |
|---|---|
| `export_netlist.py <PrjPcb> <out.json>` | compiled project netlist (components, params, nets, pins) |
| `sheet_report.py <netlist.json> <Sheet.SchDoc>` | per-sheet parts + pin→net list |
| `pcb_pad_nets.py <PcbDoc> <out.json>` | PCB pad→net map (what Altium last synced) |
| `compare_sch_pcb.py <netlist.json> <pads.json>` | connectivity groups that differ between SCH and PCB |
| `render_svg.py <outdir> <Sheet.SchDoc>...` | SVG render of a sheet (convert to PNG with cairosvg to look at it) |

## Trust notes

- Schematic vs PCB connectivity: 125 of 146 PCB nets identical. Differences are the
  SPI/I2C rename on the ADC bus (schematic changed after last ECO) and the repeated
  LPF channels (see below).
- **Unverified:** repeated LPF channels (Repeat sheet under ADC.SchDoc) come out
  unconnected to AINx / ADCINx, while the PCB has them connected. Either the parser
  misses Repeat port connections or the schematic changed. Don't trust multi-channel
  connectivity until confirmed with an Altium compile.
- The C0 `AltiumCompilation` API works but its structural graph has no designators;
  use `AltiumDesign.to_netlist()` for reading.
