# TreeMinder Compact PCB 3D-Printable Enclosure

Parametric, support-free 3D-printable enclosure for [`treeminder.kicad_pcb`](treeminder.kicad_pcb) (`39.0 x 30.0 x 1.6 mm`), generated from [`treeminder_case.scad`](treeminder_case.scad).

![TreeMinder Fully Assembled](assembled.png)

> **Assembly render note:** `assembled.png` shows the closed case with a simplified USB-C plug/cable and a representative capacitive probe board. It is a CAD concept render, not a photo, a printed-fit check, or evidence of water/RF performance. Reproduce it with `render_assembled_exterior.py`.

![TreeMinder Case Preview](render.png)

Preview render is reproducible with `render_preview.py` from a Blender install; it is an exploded concept view, not a fit test.

> **Preview model note:** [`render.png`](render.png) shows the exported STL parts (`treeminder_case_base.stl`, `treeminder_case_lid.stl`, `treeminder_fit_coupon.stl`) alongside a reference PCB modeled with **actual component keepout blocks** derived from `treeminder.kicad_pcb` (`U2` shield + antenna keepout, `J1` USB-C with `0.475 mm` overhang, `J2` header body, `SW1`/`SW2` switches, and key `F.Cu` passives/ICs), not just an empty flat box.

---

## Recommended: PCB enclosure v2

The cleaner integrated design is [`pcb_case_v2/`](pcb_case_v2/README.md): a low-profile screw-fastened clamshell with an 8.5 mm tree-stand rim saddle. It keeps the electronics outside the basin and only the probe blade enters the water. The hook variants below are earlier experiments.

## Tree-stand hook variant

The hook variant uses the v8-style 8.5 mm U-saddle at the **front rim edge** so the electronics stay outside the stand and only the probe blade drops into the water. The earlier rear-hook placement is superseded. See [`HOOK_CASE_README.md`](HOOK_CASE_README.md) and [`hook_case_render.png`](hook_case_render.png). Rim thickness is assumed ~6.5 mm; print the hook coupon first.

## Probe-head variant

A second variant keeps the **Capacitive Soil Moisture Sensor v2.0 head electronics inside the case** using a front drop-leg; only the thin blade exits. See [`PROBE_CASE_README.md`](PROBE_CASE_README.md) and [`probe_case_render.png`](probe_case_render.png). Probe dimensions are assumptions from the old case CAD/photos, so print its fit coupon first.

## Deliverables

- [`treeminder_case.scad`](treeminder_case.scad) — Fully parametric OpenSCAD source (`part = "base" | "lid" | "coupon" | "assembly"`)
- [`treeminder_case_base.stl`](treeminder_case_base.stl) — Base tray (`42.8 x 33.8 x 8.8 mm`, binary STL)
- [`treeminder_case_lid.stl`](treeminder_case_lid.stl) — Slip-fit lid with outside skirt (`45.8 x 36.8 x 7.6 mm` in print orientation, binary STL)
- [`treeminder_fit_coupon.stl`](treeminder_fit_coupon.stl) — Single-piece tolerance & port-fit test coupon (`42.8 x 20.6 x 8.8 mm`, binary STL)
- [`VERIFY.md`](VERIFY.md) — Automated binary STL mesh checks and PCB courtyard clearance verification
- [`render.png`](render.png) — Exploded assembly + print-orientation preview

---

## Dimensions & Architecture

| Parameter | Value (mm) | Notes |
| --- | ---: | --- |
| PCB size (`pcb_w x pcb_d x pcb_t`) | `39.0 x 30.0 x 1.6` | From `treeminder.kicad_pcb` `Edge.Cuts` |
| Pocket clearance (`pcb_clear`) | `0.30` / side | `39.6 x 30.6 mm` internal board pocket |
| Base wall / floor (`wall_t` / `floor_t`) | `1.60` / `1.60` | `4 x 0.4 mm` perimeters; `8 x 0.2 mm` layers |
| Under-PCB clearance (`under_pcb`) | `2.00` | Clears `B.Cu` solder fillets and `J1`/`J2` THT tails |
| Above-PCB clearance (`above_pcb`) | `5.00` | Clears `U2` (`3.2 mm`) and `J1` (`3.26 mm`); see `J2` caveat below |
| Lid roof thickness (`lid_roof_t`) | `1.20` | Meets `<= 1.2 mm` over antenna keepout (`6 x 0.2 mm` layers) |
| Lid skirt clearance (`lid_clear`) | `0.30` / side | Slip/friction fit (within `0.25–0.35 mm` target) |
| Lid skirt wall / overlap | `1.20` / `5.00` | `3 x 0.4 mm` perimeters; engages base walls from `Z = 3.8..8.8 mm` |
| Base tray outer (`base_w x base_d x base_wall_h`) | `42.8 x 33.8 x 8.8` | Upright print orientation (`45°` `0.4 mm` top rim lead-in chamfer) |
| Lid outer (`lid_w x lid_d x lid_total_h`) | `45.8 x 36.8 x 7.6` | Inverted print orientation (roof down on bed) |
| Assembled outer envelope | `45.8 x 36.8 x 11.4` | `floor (1.6) + under (2.0) + pcb (1.6) + above (5.0) + roof (1.2)` |

---

## Coordinate Mapping (KiCad PCB -> Case)

In `treeminder.kicad_pcb`, `Edge.Cuts` spans `kx = 100.0 .. 139.0 mm` (left to right) and `ky = 100.0 .. 130.0 mm` (top/antenna to bottom/buttons, KiCad Y-down). In [`treeminder_case.scad`](treeminder_case.scad), the right-handed local PCB frame `(px, py)` with `F.Cu` facing `+Z` maps as:

- `px = kx - 100.0` (`0.0 .. 39.0 mm`, `+X` = left USB-C edge -> right `J2` edge)
- `py = 130.0 - ky` (`0.0 .. 30.0 mm`, `+Y` = front/south button edge -> back/north antenna edge)
- Assembly XY origin `(0, 0)` is the base tray outer bottom-left corner, so `X_asm = px + 1.9`, `Y_asm = py + 1.9`.
- Assembly Z stackup: `Z = 0.0..1.6` base floor, `Z = 1.6..3.6` under-PCB cavity, `Z = 3.6..5.2` PCB, `Z = 5.2..10.2` upper cavity, `Z = 10.2..11.4` lid roof.

| Feature | KiCad `(kx, ky)` (mm) | Local PCB `(px, py)` (mm) | Case Geometry |
| --- | --- | --- | --- |
| Antenna keepout (`U2`) | `108.5..128.5 x 101.0..107.5` | `8.5..28.5 x 22.5..29.0` | Plastic-only zone; zero posts/ribs/labels; `1.2 mm` roof |
| `J1` USB-C receptacle | `(103.20, 115.30)` | `(3.20, 14.70)` | Left U-slot `10.0 mm` wide x `4.8 mm` tall (`Z = 5.0..9.8`) |
| `J2` 3-pin probe header | `136.00, 111.50..116.58` | `36.00, 13.42..18.50` | Right U-slot `8.6 mm` wide x `5.0 mm` tall (`Z = 5.0..10.0`) |
| `J2` cable strain-relief slot | `139.0, 121.00..124.20` | `39.0, 5.80..9.00` | Right U-slot `3.2 mm` wide x `3.4 mm` tall (`Z = 5.6..9.0`), `2.7 mm` pillar from `J2` |
| `SW1` RESET switch | `(105.40, 127.30)` | `(5.40, 2.70)` | `3.2 mm` diameter lid hole |
| `SW2` BOOT switch | `(133.60, 127.30)` | `(33.60, 2.70)` | `3.2 mm` diameter lid hole |
| Hold-down boss `TL` / Base `TL` | `100.3..102.5 x 104.2..107.8` | `0.3..2.5 x 22.2..25.8` | `1.10 mm` min gap to `C4`, `6.00 mm` to antenna keepout |
| Hold-down boss `TR` / Base `TR` | `136.2..138.7 x 100.4..103.4` | `36.2..38.7 x 26.6..29.6` | `6.33 mm` min gap to `J2`, `7.70 mm` to antenna keepout |
| Hold-down boss `BL` / Base `BL` | `100.3..102.5 x 121.6..124.8` | `0.3..2.5 x 5.2..8.4` | `0.40 mm` min gap to `SW1` courtyard (`0.98 mm` to `J1`) |
| Hold-down boss `BR` / Base `BR` | `133.6..135.8 x 121.2..124.6` | `33.6..35.8 x 5.4..8.8` | `0.60 mm` min gap to `SW2`; keeps `3.5 mm` wire channel to strain slot |
| Lid removal notch | `114.5..124.5, 130.0` | `14.5..24.5, 0.0` | `10.0 x 2.2 mm` bottom-rim notch on front/south skirt |

---

## Print Orientation & Recommended Slicer Settings

Both the base and lid use matching open-top/open-bottom U-notches at the USB-C, `J2`, and strain-relief ports, plus a `45°` rim chamfer, so **every part prints 100% support-free**:

- **Nozzle / Layer height:** `0.4 mm` nozzle, `0.20 mm` layer height (`0.20 mm` first layer)
- **Material:** PLA or PETG (PETG preferred if deployed outdoors/warm environments)
- **Perimeters / Infill:** `3–4` perimeters (fills `1.2 mm` and `1.6 mm` walls solidly), `20%` gyroid infill for floor/posts
- **Supports:** **None**
- **Orientations (already pre-oriented in STLs with `z_min = 0`):**
  - `treeminder_case_base.stl`: Floor flat on build plate, pocket opening up.
  - `treeminder_case_lid.stl`: Outer roof flat on build plate, skirt and 4 hold-down bosses pointing up.
  - `treeminder_fit_coupon.stl`: Flat floor on build plate.
- **Elephant-foot compensation:** Recommended `0.1–0.15 mm` in slicer so the first-layer roof rim of the inverted lid does not tighten the bottom mouth of the skirt.

---

## Fit Coupon Instructions (`treeminder_fit_coupon.stl`)

Print `treeminder_fit_coupon.stl` first (~1.77 cm^3, fast test print) before printing the full case:

1. **PCB pocket & side-port check:** Drop the middle section of the TreeMinder PCB into the `39.6 mm` tray slice with `J1` seated in the left `10.0 mm` U-slot and `J2` aligned with the right `8.6 mm` U-slot. Confirm the `0.475 mm` USB-C overhang clears the left wall and the board drops cleanly onto the `2.0 mm` side ledges without binding.
2. **USB-C plug check:** Insert your USB-C cable into `J1` while seated in the coupon to verify plug clearance in the `10.0 mm` wall slot.
3. **Button & strain-relief gauge:** Test a paperclip/stylus in the `3.2 mm` circular hole and test your probe wire bundle in the `3.2 mm` strain-relief slot on the front flange.
4. **Lid slip-fit gauge:** Check the `13.2 mm` (`12.6 + 2 * 0.30 mm`) U-channel on the right side of the flange against a `12.6 mm` gauge (or against a second printed coupon's `12.6 mm` tray section). If too tight or too loose, adjust `lid_clear` (default `0.30`, range `0.25–0.35 mm`) or `pcb_clear` (default `0.30`) at the top of [`treeminder_case.scad`](treeminder_case.scad) and re-export.

---

## Assembly Steps

1. Trim any stray stringing inside the 4 corner pocket corners and the underside of the lid skirt.
2. Drop the TreeMinder PCB (`F.Cu` up) into `treeminder_case_base.stl`, guiding the overhanging `J1` USB-C shell into the left U-slot first so the board settles flat onto all 4 corner posts (`Z = 3.6 mm`).
3. If using a soldered/wired probe cable on `J2`, route the wire around the right-wall pillar between `J2` and the `3.2 mm` strain-relief slot so the cable exits through the strain-relief notch.
4. Align `treeminder_case_lid.stl` (`3.2 mm` button holes over `SW1`/`SW2` at the front/south end, matching the `USB-C` and `J2` skirt notches) and press straight down until the 4 internal hold-down bosses seat against the bare PCB corners.
5. To open, hold the exposed lower `3.8 mm` of the base tray and lift at the front `10.0 mm` thumbnail removal notch.

---

## Caveats & Physical Constraints

1. **Prototype fit only:** This enclosure is designed solely for bench/prototype mechanical fit. It is **not** weatherproof/waterproof (open port notches, button holes, unsealed slip seam), and **no** IP ingress, thermal, drop, or RF/EMC antenna detuning validation has been performed.
2. **`J2` vertical header height conflict (important):** `treeminder.kicad_pcb` uses `PinHeader_1x03_P2.54mm_Vertical` for `J2`. An uncut vertical 2.54 mm male header stands `~8.5 mm` above `F.Cu` (`~12–14 mm` with a vertical DuPont female plug), which **exceeds** the `5.0 mm` internal clearance above `F.Cu` (`Z = 5.2..10.2 mm`). The `11.4 mm` case profile + right-side `8.6 x 5.0 mm` opening is physically credible **only** if `J2` is populated with **direct-soldered probe wires**, **trimmed/bent pins**, or a **right-angle 2.54 mm header** exiting out the right-side opening. To accommodate a full-height vertical header + vertical socket, increase `above_pcb` in `treeminder_case.scad` (e.g., to `10–15 mm`) or add a top lid cutout over `J2`.
3. **Recessed `SW1` / `SW2` switches:** `C&K PTS636Sx25` switches are `2.5 mm` tall above `F.Cu`, leaving their actuators `~2.5 mm` below the lid's inner ceiling (`~3.7 mm` below the outer top surface). Press RESET (`SW1`) and BOOT (`SW2`) through the `3.2 mm` holes using a pen tip, paperclip, or small stylus.
4. **USB-C `J1` recess depth:** Although `J1` protrudes `0.475 mm` past the PCB left edge (`kx = 99.525`), the `1.6 mm` base wall + `0.30 mm` lid skirt clearance + `1.2 mm` lid skirt leaves the receptacle front recessed `~2.93 mm` behind the outer lid face. Standard USB-C plugs (`~6.5 mm` metal shell) engage properly, whereas plugs with unusually short metal shells or wide strain-relief boots (`> 10.0 x 4.8 mm`) may bottom against the lid skirt notch.
5. **Friction-fit sensitivity:** Without screws or snap clips, lid retention relies on the `0.30 mm` slip/friction skirt overlap (`5.0 mm`). Printer extrusion variance or Z-seam bulges can noticeably tighten or loosen the fit—always validate with `treeminder_fit_coupon.stl` first.
