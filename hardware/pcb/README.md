# TreeMinder compact carrier PCB

This is the compact two-layer carrier board for the FCC-module path:
**Espressif ESP32-C3-WROOM-02-N4**, FCC ID **2AC7Z-ESPC3WROOM**.

The schematic, netlist, routing, and DRC were generated and reviewed locally. Final DRC reports **0 violations, 0 unconnected pads, 0 footprint errors**. That is a CAD check, not FCC approval, RF validation, fabrication sign-off, or enclosure-fit proof.

## Files

- `treeminder.kicad_sch` — schematic
- `treeminder.net` — exported netlist used as the PCB connectivity contract
- `treeminder.kicad_pcb` — routed board
- `treeminder.kicad_pro` — KiCad project
- `fp-lib-table`, `sym-lib-table` — project library tables
- `Espressif.pretty/` — vendored official Espressif module footprint; see `Espressif.pretty/LICENSE.md`
- `route_board.py` — reproducible pcbnew routing/zone script
- `scripts/` — schematic and initial board builders (portable paths)
- `BOM.md`, `BOM_JLC.csv` — bill of materials with candidate LCSC numbers
- `drc.rpt`, `FINISH_REPORT.md`, `FINISH_ROUTE_REPORT.md` — verification notes
- `renders/` — top, isometric, and bottom PCB images
- `fab/` — Gerbers, drill files, placement CSV, and fabrication README

## Board facts

- Outline: **39 × 30 mm**
- Layers: **2**
- Radio: ESP32-C3-WROOM-02-N4 on-board PCB antenna, **U2 on B.Cu**
- Antenna rule area: `(108.5, 101.0)` to `(128.5, 107.5)` mm, no tracks/vias/pads/pour
- USB-C: native USB Serial/JTAG; ESD protection on D−, D+, and VBUS via U3
- Probe: **3-pin 2.54 mm header** to match the ALMOCN probe lead, no adapter needed
- EN: 10 kΩ pull-up plus **C5 1 µF** to GND for power-on RC delay
- No battery, no audio, no second radio

## Renders and assembly caveat

See `renders/top.png`, `renders/bottom.png`, and `renders/iso.png`. These are footprint-level CAD renders: pads, traces, silkscreen, board outline, and antenna keepout are visible; component body models are not installed. Because U2 is bottom-side, the module footprint is best seen in `renders/bottom.png`.

Two-sided assembly is required. Confirm the real module height and antenna clearance against the new enclosure before ordering.

## Opening in KiCad

Open `treeminder.kicad_pro` with KiCad 9 or newer. The Espressif footprint is vendored next to the project; stock KiCad libraries are referenced through `KICAD9_FOOTPRINT_DIR` and `KICAD9_SYMBOL_DIR`.

## DRC reproduction

With a local KiCad 9.0.8 installation:

```sh
kicad-cli pcb drc --output drc.rpt treeminder.kicad_pcb
```

## Ordering / quoting

Use the package in `fab/`:

```sh
treeminder-gerbers-drill.zip
treeminder-pos.csv
BOM_JLC.csv
```

Ask for two-sided SMT assembly. LCSC numbers are candidate parts from public listings and must be rechecked for stock, price, packaging, and footprint match before a real order.

## Important caveat

This board uses a certified radio module, but the **finished product is not FCC certified**. The final host still needs Part 15B compliance, labeling, manual notices, RF-exposure review, antenna/enclosure validation, and lab/TCB scope confirmation before sale.
