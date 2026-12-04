# TreeMinder case with enclosed probe head

This variant of the compact PCB enclosure adds a front drop-leg that holds the **Capacitive Soil Moisture Sensor v2.0 head electronics inside the case**, with only the thin sensing blade exiting. It replaces the earlier arrangement where the probe head and cable were external.

![Probe-head case](probe_case_render.png)

> This is a CAD prototype render. Probe dimensions were inferred from the existing printed case CAD and user photos, not measured from the exact probe in hand. Print the fit coupon before the full case.

## Files

- `treeminder_case_probe.scad` — parametric OpenSCAD source (`part="base" | "lid" | "coupon" | "pcb_keepouts" | "probe_ref" | "assembly"`)
- `treeminder_case_probe_base.stl` — base with main PCB tray, wire-curl bay, probe-head pocket and blade-exit collar
- `treeminder_case_probe_lid.stl` — lid with skirt, probe-head hold-down tongue and J2/USB/button openings
- `treeminder_case_probe_coupon.stl` — small fit coupon for probe pocket, blade slot and lid fit
- `PROBE_CASE_VERIFY.md` — mesh and source-reproduction checks
- `probe_case_render.png` — concept render, reproducible with `render_probe_case.py`

## Dimensions

| Item | Value |
|---|---:|
| Base print envelope | 42.8 × 75.4 × 12.8 mm |
| Lid print envelope | 45.8 × 78.4 × 13.4 mm |
| Fit coupon envelope | 42.8 × 34.2 × 8.8 mm |
| Main PCB | 39 × 30 × 1.6 mm |
| Probe-head clear width | 23.6 mm |
| Probe electronics length allowance | 22 mm |
| Wire-curl bay length | 16 mm |
| Blade-exit slot | 22.9 × 2.5 mm |

Assembled height is about **16.4 mm**. The front drop-leg is deliberately at the opposite end from the antenna keepout; no screws, inserts, ribs or wire channel are placed near the antenna area.

## Fit assumptions

- Sensor top PCB width ~22.5–23.0 mm, based on the existing printed case CAD and photo.
- Electronics portion ~21 mm past the `Soil Sensor v2.0` silkscreen line.
- Allow generous clearance for the JST/DuPont connector and cable curl inside the 16 mm bay.
- Confirm these dimensions on your actual probe with the coupon before printing the full case.

## Printing and assembly

- 0.4 mm nozzle, 0.2 mm layers, PLA or PETG.
- Base prints floor-down; lid prints roof-down; coupon prints flat.
- No supports are intended, but this has not been slicer-verified.
- Insert the probe head into the front drop-leg with the blade exiting the narrow front slot.
- Route the probe wires through the curl bay to J2 on the right side of the main PCB tray.
- Fit the lid so its tongue closes over the blade slot as a strain-relief clamp.
- USB-C remains on the left; RESET/BOOT remain accessible through the lid.

## Caveats

Prototype mechanical fit only. No physical print, waterproofing, water immersion, RF/antenna detuning, thermal or drop testing has been performed. Do not treat this as an enclosed or water-rated device.
