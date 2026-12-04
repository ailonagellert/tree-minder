# TreeMinder compact carrier PCB

This is the compact two-layer carrier board for the FCC-module path:
**Espressif ESP32-C3-WROOM-02-N4**, FCC ID **2AC7Z-ESPC3WROOM**.

The schematic, netlist, routing, and DRC were generated locally. The final DRC reports **0 violations, 0 unconnected pads, 0 footprint errors**. That is a CAD check, not FCC approval, RF validation, or fabrication sign-off.

## Files

- `treeminder.kicad_sch` — schematic
- `treeminder.net` — exported netlist used as the PCB connectivity contract
- `treeminder.kicad_pcb` — routed board
- `treeminder.kicad_pro` — KiCad project
- `fp-lib-table`, `sym-lib-table` — project library tables
- `Espressif.pretty/` — vendored official Espressif module footprint; see `Espressif.pretty/LICENSE.md` for its CC-BY-SA 4.0 terms and electronic-design exception
- `route_board.py` — reproducible pcbnew script used for routing/zone fill
- `BOM.md` — bill of materials
- `FINISH_REPORT.md` — routing and verification notes
- `drc.rpt` — final DRC report
- `renders/` — top, isometric, and bottom PCB images

## Renders

See `renders/top.png` and `renders/iso.png`. These are footprint-level CAD renders: pads, traces, silkscreen, board outline, and antenna keepout are visible; component body models are not installed.

## Board facts

- Outline: **39 × 30 mm**
- Layers: **2**
- Radio: ESP32-C3-WROOM-02-N4 on-board PCB antenna
- Antenna rule area: `(108.5, 101.0)` to `(128.5, 107.5)` mm, no tracks/vias/pads/pour
- USB-C: native USB Serial/JTAG through 0 Ω R4/R5
- Probe: JST PH 3-pin, 3V3 / GND / analog AO
- No battery, no audio, no second radio

## Opening in KiCad

Open `treeminder.kicad_pro` with KiCad 9 or newer. The Espressif footprint is vendored next to the project; stock KiCad libraries are referenced through `KICAD9_FOOTPRINT_DIR` and `KICAD9_SYMBOL_DIR`.

## DRC reproduction

With a local KiCad 9.0.8 sysroot:

```sh
S=/path/to/kicad-sysroot
bwrap --ro-bind / / --bind "$PWD/.." "$PWD/.." --tmpfs /usr/share \
  --bind "$S/usr/share/kicad" /usr/share/kicad \
  --setenv LD_LIBRARY_PATH "$S/usr/lib/x86_64-linux-gnu" \
  --setenv KICAD9_FOOTPRINT_DIR /usr/share/kicad/footprints \
  --chdir . -- "$S/usr/bin/kicad-cli" pcb drc --output drc.rpt treeminder.kicad_pcb
```

## Important caveat

This board uses a certified radio module, but the **finished product is not FCC certified**. The final host still needs Part 15B compliance, labeling, manual notices, RF-exposure review, antenna/enclosure validation, and lab/TCB scope confirmation before sale.
