# TreeMinder PCB enclosure v2

Recommended enclosure concept for the compact 39 × 30 mm carrier PCB. This replaces the earlier hook-on variants: the case is a low-profile, screw-fastened clamshell with an integrated tree-stand rim saddle. The electronics stay outside/above the basin; only the probe blade drops into the water.

![v2 mounted on stand rim](preview_v2/showcase_v2_mounted_rim.png)

![v2 basin probe orientation](preview_v2/showcase_v2_basin_probe.png)

## Files

- `treeminder_pcb_case_plate_v2.stl` — two-part print plate, 58 × 81 × 25 mm, 2 components
- `treeminder_pcb_case_bottom_v2.stl` — lower body, 58 × 35 × 25 mm, 1 component
- `treeminder_pcb_case_top_v2.stl` — top lid, 58 × 35 × 18 mm, 1 component
- `NOTES.md` — original AGY design notes, dimensions and revision rationale
- `build_pcb_case_v2.py`, `verify_pcb_case_v2.py`, `render_showcase_v2.py` — source scripts
- `preview_v2/`, `qa_v2/` — concept and QA renders

## Design highlights

- Integrated 8.5 mm basin rim saddle for an assumed ~6.5 mm rim.
- Bottom blade exit slot is 21.6 × 2.5 mm.
- Four M3 heat-set insert corners plus two alignment dowels; M3 × 8–12 mm socket-head cap screws are recessed flush.
- USB-C cutout 13.2 × 7.4 mm; J2 DuPont/probe wire-curl room is retained.
- Width reduced from v1's 46 mm to 35 mm; plastic volume reduced about 48%.
- Tapered basin drop-leg; lower front deck keeps USB-C and electronics clear.

## Printing

PETG or ASA suggested; 0.20 mm layers, 0.42 mm line width. Print `treeminder_pcb_case_plate_v2.stl` as the flat two-part plate. The lower body may need supports only under the wing at Z=7.8 mm; the lid prints upside-down support-free. Heat-set M3 inserts, real stand rim, probe blade, DuPont plug and USB-C plug still need physical fit checks.

## Caveats

CAD prototype only. No physical print, stand fit, water immersion, drop, RF, or long-term durability test was performed. Screws/inserts are not included. Source PNG metadata was stripped; ICC profiles were preserved.

See [`VERIFY.md`](VERIFY.md) for mesh checks performed in the public repo.
