# TreeMinder Probe-Head Case with Tree-Stand Rim Hook

This variant of the TreeMinder probe-head enclosure adds a **printed plastic tree-stand basin rim hook (U-saddle)** on the back (`+Y`) wall of the main PCB-tray base, allowing the assembled case to hang vertically on the side/rim of a tree stand so the capacitive moisture sensing blade dips downward (`-Y`) into the basin water.

![Probe-head hook case](hook_case_render.png)

> Prototype CAD only. Rim and sensor fit dimensions are derived from earlier CAD/reference notes, not measured on physical parts in hand. Print and check the fit coupon before printing the full case.

## Files

- `treeminder_case_probe_hook.scad` — parametric OpenSCAD source (`part="base" | "lid" | "coupon" | "pcb_keepouts" | "probe_ref" | "assembly"`, no external or absolute paths)
- `treeminder_case_probe_hook_base.stl` — base with main PCB tray, front drop-leg, blade-exit collar, and rear `+Y` tree-stand rim U-hook
- `treeminder_case_probe_hook_lid.stl` — removable slip-fit lid with skirt, probe-head hold-down tongue, button sleeves, and USB-C / J2 / blade openings
- `treeminder_case_probe_hook_coupon.stl` — single-piece fit coupon testing PCB pocket, USB-C/J2 slots, button hole, strain-relief slot, lid channel, probe bay, blade slot, and the `8.50 mm` rim hook U-saddle
- `HOOK_CASE_VERIFY.md` — STL mesh integrity, OpenSCAD re-export, and assembled clearance checks
- `hook_case_render.png` — concept render showing the rear U-hook and front probe blade

## Envelope & Hook Dimensions

| Item | Value |
|---|---:|
| Base print envelope (`X × Y × Z`) | `56.40 × 81.30 × 12.80 mm` |
| Lid print envelope (`X × Y × Z`) | `45.80 × 78.40 × 13.40 mm` |
| Fit coupon print envelope (`X × Y × Z`) | `56.40 × 49.90 × 8.80 mm` |
| Assembled envelope (`X × Y × Z`) | `57.90 × 82.80 × 16.40 mm` |
| Main PCB | `39.00 × 30.00 × 1.60 mm` |
| Probe-head bay / blade-exit slot | `23.60 mm` wide / `22.90 × 2.50 mm` |
| Nominal basin rim thickness (assumed) | `~6.50 mm` |
| Hook U-saddle open slot width (`hook_slot_w`) | `8.50 mm` (`X_asm = 44.30 .. 52.80`) |
| Hook drop-lip thickness (`hook_wall_t`) | `3.60 mm` (`9 × 0.40 mm` nozzle perimeters) |
| Hook top bridge thickness (`hook_bridge_t`) | `4.00 mm` (`10 × 0.40 mm` perimeters) |
| Hook drop depth below U-slot roof | `11.70 mm` (`Y_asm = 24.00 .. 35.70`) |
| Internal alignment rib (`hook_rib_protrude`) | `0.80 mm` (`7.70 mm` min throat, `45°` flanks) |
| Mouth lead-in chamfer (`hook_chamfer_x × y`) | `1.20 × 1.50 mm` (flares mouth to `9.70 mm`) |
| Outer corner fillet radius (`hook_fillet_r`) | `1.00 mm` |
| Under-skirt neck (`Z = 0 .. 2.60 mm`) | `X_asm = 31.20 .. 41.60` (`0.40 mm` clear below lid skirt) |

## Coordinate Mapping

1. **KiCad PCB (`treeminder.kicad_pcb`, `Edge.Cuts 100..139 × 100..130`) to PCB local (`px, py`)**:
   - `px(kx) = kx - 100.0` (`0 .. 39.0 mm`, `+X` right; `J1` USB-C left, `J2` probe header right)
   - `py(ky) = 130.0 - ky` (`0 .. 30.0 mm`, `+Y` back/north; `SW1`/`SW2` front, antenna keepout back)
2. **PCB local to Assembly frame (`base_ox = pcb_ox = 1.9`, `pcb_oy = 1.9`)**:
   - `X_asm = px + 1.9` (main base tray outer `X = 0 .. 42.8 mm`, lid outer `X = -1.5 .. 44.3 mm`)
   - `Y_asm = py + 1.9` (drop-leg front collar `Y = -41.6 mm`, main tray `Y = 0 .. 33.8 mm`, hook bridge `Y = 35.7 .. 39.7 mm`)
   - `Z_asm` (base bottom `Z = 0`, main PCB bottom `Z = 3.6 mm`, base top `Z = 12.8 mm`, lid roof `Z = 16.4 mm`)
3. **Assembly frame to Base Print coordinates (`base_print`)**:
   - `X_print = X_asm` (`0 .. 56.40 mm`)
   - `Y_print = Y_asm + 41.60` (`0 .. 81.30 mm`; drop-leg `0..41.6`, main tray `41.6..75.4`, hook `65.6..81.3`)
   - `Z_print = Z_asm` (`0 .. 12.80 mm`)

## Keepout & Feature Clearance

- **Antenna keepout** (`KiCad x=108.5..128.5, y=101.0..107.5` -> `X_asm = 10.4..30.4, Y_asm = 24.4..30.9`): No screws, metal, inserts, wires, or internal ribs are placed in the keepout. The plastic hook neck attaches at `X_asm = 31.20 .. 41.60` (`+0.80 mm` right of the antenna X-band) and the U-body sits outside the lid back wall (`Y_asm >= 35.70`).
- **USB-C (`J1`)**: Left wall (`X_asm = 0`) remains completely open when printed and when mounted.
- **Buttons (`SW1` RESET, `SW2` BOOT)**: Lid roof openings (`Z_asm = 16.4`) remain completely unobstructed while mounted.
- **Probe header (`J2`) & strain-relief slot**: Preserved on the right wall (`X_asm = 42.8`, `Y_asm = 13.56..22.16` and `7.70..10.90`). The hook drop-lip stops at `Y_asm = 24.00` (`1.84 mm` above `J2`).
- **Probe drop-leg & blade**: Front `-Y` drop-leg (`X_asm = 8.0..34.8`, `Y_asm = -41.6..-16.0`) and `22.90 × 2.50 mm` blade slot are unchanged.
- **Lid clearance**: Under-skirt neck (`Z = 0..2.60`) clears the lid skirt bottom (`Z = 3.00`) by `0.40 mm`, and the hook bridge (`Y_asm >= 35.70`) clears the lid back wall (`Y_asm = 35.30`) by `0.40 mm`.

## Fit Assumptions

- **Basin rim thickness**: Assumed `~6.50 mm` nominal thickness from the earlier `v8` printed prototype notes, with `8.50 mm` U-slot width (`+2.00 mm` nominal clearance) and `7.70 mm` minimum throat at the `0.80 mm` internal alignment rib (`+1.20 mm` clearance).
- **Rolled/flared rim lips**: If the tree stand has a rolled top lip wider than `8.50 mm` or thicker than `7.70 mm` at the rib depth (`~7.2 mm` below rim top), it will bind unless `hook_slot_w` / `hook_rib_protrude` are adjusted in `treeminder_case_probe_hook.scad`.
- **Probe dimensions**: Same as the base probe-head variant (`~22.5–23.0 mm` wide top PCB, `~21 mm` electronics length past silkscreen, `1.6 mm` FR4).

## Printing and Assembly

- **Settings**: `0.4 mm` nozzle, `0.2 mm` layer height, PLA or PETG (PETG recommended near water / flex resilience), `3–4` perimeters, `20–30%` infill.
- **Orientation & supports**: **Support-free** in all three parts — base prints floor-down (`Z_min = 0`), lid prints roof-down (`Z_min = 0`), coupon prints flat (`Z_min = 0`). The X-Y plane U-hook prints with continuous horizontal perimeters along the bending axis for maximum strength and zero overhangs.
- **Assembly**:
  1. Print and verify `treeminder_case_probe_hook_coupon.stl` against your PCB, probe blade, and tree-stand basin rim first.
  2. Seat the Capacitive Soil Moisture Sensor v2.0 head in the front drop-leg with its blade exiting the `22.90 mm` front slot.
  3. Route the internal 3-wire cable through the wire-curl bay and right-side partition saddle (`Z >= 6.20`) to `J2` on the main PCB.
  4. Seat the main PCB onto the 4 corner posts (`Z = 3.60`), then press the slip-fit lid downward onto the base until its tongue closes the blade slot (`Z = 4.10`).
  5. Hang the assembled enclosure vertically (`-Y` blade pointing down into the water) over the tree-stand basin rim via the rear `8.50 mm` U-hook.

## Caveats & Unverified Fit Risks

- **No physical print or fit test performed**: Neither the rim hook nor the probe-head compartment has been slicer-checked or physically printed/fitted on a real tree stand.
- **J2 external access while hung**: Because the U-slot hangs on the right (`+X`) side (`X_asm = 44.30..52.80`), the tree-stand basin wall passes vertically outside the right wall while mounted; internal `J2` wiring works normally, but plugging an external cable into `J2` requires lifting the case off the rim.
- **Lateral cantilever lean**: Hanging from the right-corner hook offsets the center of mass leftward (`~27 mm` in `-X`), causing the right outer wall of the lid (`X_asm = 44.30`) to rest lightly against the inside of the basin wall (a small `~2–3°` inward lean depending on rim flare).
- **Environmental / RF**: No waterproofing, water-immersion, RF/antenna detuning, thermal, or drop testing has been performed.
