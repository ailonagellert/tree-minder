# TreeMinder probe-head case with corrected rim hook

This variant copies the **v8 cradle-lip idea** (8.5 mm U-saddle for a ~6.5 mm basin rim) but moves the hook to the **front rim edge** so the electronics case stays outside the tree stand and only the probe blade hangs into the water.

![Corrected hook case](hook_case_render.png)

> The earlier rear-hook revision hung the whole case inside the basin. It is superseded by this file set.

## What was checked from v8

Source: `/mnt/web/3dscan/esp32_moisture_case/esp32_moisture_case_L_plate_rigid_v8.stl`, **96.7 × 47.3 × 20.3 mm**, 3,020 triangles. The v8 design notes describe a basin rim cradle lip at `X=22.5..26.0 mm`, `Z=1.5..8.0 mm`, forming an 8.5 mm U-saddle for the ~6.5 mm stand rim. The mounted reference photo shows the electronics wing resting outside/on the rim while the probe leg drops into the water. We reused the saddle dimensions, not the v8 geometry itself.

## Files

- `treeminder_case_probe_hook.scad` — corrected parametric source
- `treeminder_case_probe_hook_base.stl` — base with front rim hook
- `treeminder_case_probe_hook_lid.stl` — unchanged lid
- `treeminder_case_probe_hook_coupon.stl` — fit coupon with rim hook gauge
- `HOOK_CASE_VERIFY.md` — mesh and source-reproduction checks
- `hook_case_render.png` — concept render, reproducible with `render_hook_case.py`

## Mount orientation

- Hook bridge: `Y_asm = 0.4..4.4 mm`, at the front rim edge of the main tray.
- Hook lip tip: `Y_asm = -11.7 mm`, toward the water side.
- Case body: `Y_asm = 0..33.8 mm`, outside the stand.
- Probe blade: exits at `Y_asm = -41.6 mm`, hanging down into the basin.
- Hook X span: `31.2..56.4 mm`; U-slot `44.3..52.8 mm`.
- Antenna keepout `X=10.4..30.4, Y=24.4..30.9` is clear; J2 at right wall `Y=13.56..22.16` is clear.

## Hook dimensions

| Item | Value |
|---|---:|
| Nominal basin rim thickness assumed | ~6.5 mm |
| U-saddle slot width | 8.5 mm |
| Minimum throat at alignment rib | 7.7 mm |
| Drop-lip wall thickness | 3.6 mm |
| Bridge thickness | 4.0 mm |
| Corner fillet | 1.0 mm |
| Mouth lead-in chamfer | 1.2 × 1.5 mm |

## Print and fit

0.4 mm nozzle, 0.2 mm layers, PLA or PETG; no supports intended. Print the coupon first and check the actual stand rim, rolled lip, and probe blade. Rim thickness came from the old prototype notes, not a measurement of your current stand.

## Caveats

CAD prototype only. No physical print, stand fit, waterproofing, RF, or long-term water-immersion test was performed. The hook is plastic; no metal or screws are placed near the antenna.
