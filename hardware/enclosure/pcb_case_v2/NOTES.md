# TreeMinder Custom Carrier PCB Enclosure (`treeminder_pcb_case` — v1)

Compact, screw-fastened 2-piece 3D-printable enclosure for the custom **TreeMinder** carrier PCB (`treeminder.kicad_pcb` at commit [`9ae103ef`](https://github.com/ailonagellert/tree-minder/tree/9ae103ef0351803880cf1dc6a6d017cd002e8725/hardware/pcb)) paired with a vertical Capacitive Soil Moisture Sensor `v2.0` mounted over a Christmas tree stand basin rim.

## Source & Revision History
- **`v1`** (`build_pcb_case_v1.py`, `verify_pcb_case_v1.py`): Initial single-material, 2-piece horizontal-split enclosure with 4× M3 heat-set insert corners, 2× alignment dowel pins, protected internal probe top & JST blocker, `8.5 mm` basin rim saddle + cradle lip, and `J1` USB-C cutout. Flat perimeter flange at `Z = 19.60 mm` leaves clean room for a `v2` TPU perimeter gasket once `v1` fit is verified.

---

## Key Dimensions & Basis Labels

### Carrier PCB Datums (**from KiCad PCB** `treeminder.kicad_pcb` @ `9ae103ef`)
- Board outline: `39.00 × 30.00 × 1.60 mm` (`X_kicad = 100.0..139.0`, `Y_kicad = 100.0..130.0`); all 17 components on `F.Cu` (`B.Cu` flat copper pour/traces only).
- Mapped into assembled case coordinates (`X_asm = 11.50 + (139.0 - X_kicad)`, `Y_asm = Y_kicad - 115.0`, `Z_asm = 10.50..12.10`):
  - `J1` USB-C receptacle (`USB4105`): centered at `Y = +0.30 mm`, mouth overhangs board edge by `0.47 mm` to `X = 50.97 mm`, height `3.16 mm` above PCB (`Z = 12.10..15.26 mm`).
  - `U2` `ESP32-C3-WROOM-02`: `18.0 × 20.0 × 3.20 mm`, antenna keepout along `-Y` side.
  - `J2` `1×3` vertical `2.54 mm` pin header: `X_kicad = 136.0` (`X = 14.50 mm`, `3.0 mm` from probe-side board edge).
  - `SW1` / `SW2` tactile switches: along `+Y` side (`Y_kicad = 127.3`, `Z_top = 14.60 mm`).

### Probe & Tree-Stand Rim Datums (**inferred from photos / prior `esp32_moisture_case` prints**)
- Capacitive Soil Moisture Sensor `v2.0`: top electronics section `~22.8 mm` wide × `~30 mm` tall (`Z = 0..30 mm` above water line), rear white JST connector at `Z = 25.0..32.5 mm` extending `5.2 mm` behind probe PCB, blade `~20.0 mm` wide × `1.6 mm` thick below shoulder notches.
- Tree-stand basin rim saddle: `8.50 mm` horizontal saddle (`X = 13.50..22.00 mm`) + `3.50 mm` outer cradle lip (`X = 22.00..25.50 mm`, `Z = 1.30..7.80 mm`), `31.0 mm` (`Y = ±15.50 mm`) lower saddle/drop-leg width.

### Enclosure & Print Parameters (**chosen for printing**)
- Overall assembled envelope: `52.80 × 46.00 × 38.50 mm` (`X × Y × Z`), `1.68 mm` walls (`4 × 0.42 mm` extrusion width), `0.40 mm` bottom chamfers, `2.50 mm` outer corner fillets.
- Horizontal split seam: flat plane at `Z = 19.60 mm` (clean `45°` side flare from `Z = 7.80 mm` up to `Z = 15.30 mm` around the rim zone; full `46.0 mm` width from `Z = 7.80 mm` at `X >= 35.0 mm` to house front M3 bosses cleanly).
- Probe pocket & JST blocker: `21.60 × 2.50 mm` bottom blade exit slot (`Z = 0..10.50 mm`); `25.00 mm` JST support block (`X = 1.18..5.80 mm` in lower body, `2.03..5.80 mm` above split to clear lid wall by `0.35 mm`).
- Fasteners & alignment:
  - 4× corner `M3` heat-set insert bores (`Ø 4.30 mm` CAD bore for `~Ø 4.0 mm` printed ID, `6.50 mm` cylindrical depth + `45°` conical blind bottom + `1.0 mm` lead-in chamfer) at `(5.60, ±16.50)` and `(48.50, ±19.00)`.
  - 4× recessed `TopLid` screw counterbores (`Ø 3.40 mm` shank, `Ø 6.20 mm` socket-head bore, `5.00 mm` clamping flange at `Z = 19.60..24.60 mm` -> pairs with `M3 × 10–12 mm` socket-head cap screws).
  - 2× tapered perimeter alignment dowel pins (`X = 28.00, Y = ±18.00 mm`).
- USB-C opening: `13.20 × 7.40 mm` (`R = 1.60 mm`) centered at `Y = +0.30 mm, Z = 13.68 mm`.

---

## Verified Mesh Checks (Blender 5.3 Re-Import QA)
All checks executed via `verify_pcb_case_v1.py` after final `build_pcb_case_v1.py` run:
- `treeminder_pcb_case_bottom_v1.stl`: `52.80 × 46.00 × 25.00 mm`, `z_min = 0.0000`, `1` component, `0` non-manifold edges, `0` boundary edges, `0` loose verts, volume `16,808.28 mm³`.
- `treeminder_pcb_case_top_v1.stl`: `52.80 × 46.00 × 20.50 mm`, `z_min = 0.0000`, `1` component, `0` non-manifold edges, `0` boundary edges, `0` loose verts, volume `18,161.87 mm³`.
- `treeminder_pcb_case_plate_v1.stl`: `52.80 × 102.00 × 25.00 mm`, `z_min = -0.0000`, `2` components, `0` non-manifold edges, `0` boundary edges, `0` loose verts, volume `34,970.14 mm³`.
- Assembled boolean collision check (`BottomLBody_Assembled` eroded `0.02 mm` vs `TopLid_Assembled`): `overlap_verts = 0`, `overlap_vol = 0.0000 mm³`.

## Unverified Downstream Steps
- Slicer preview / G-code check (recommended: PETG or ASA, `0.20 mm` layer height, `0.42 mm` line width, tree/normal supports under `BottomLBody` wing at `Z = 7.80 mm` only; `TopLid` prints upside-down support-free).
- Physical M3 heat-set insert pull/fit check and real PCB + DuPont plug + probe + tree-stand rim test fit.

---

## `v2` — Slim Stepped Aerospace Profile (`build_pcb_case_v2.py`, `verify_pcb_case_v2.py`)

### What Changed from `v1` & Why
- **Width reduced `46.00 mm -> 35.00 mm`** (`-11.0 mm`): Moved front M3 heat-set insert bores beside a sculpted `45°` USB-C pocket (`(54.30, ±13.20)`) and tucked rear M3 bores cleanly behind the sensor (`(3.70, ±13.10)`), keeping `2.10 mm` (`5 × 0.42 mm`) uniform side walls with zero side bulges or flares.
- **Basin drop-leg tapered `45°`** below `Z = 7.80 mm` down to `28.50 mm` width at `Z = 0` (`3.45 mm` walls around the `21.60 mm` blade slot).
- **Front deck stepped down `38.50 mm -> 23.40 mm`** (`-15.1 mm`, only `15.6 mm` above the `7.80 mm` rim saddle): Rear turret (`35.40 mm`) clears the `32.5 mm` probe JST & `27.54 mm` `J2` DuPont plug + wire curl, sloping `45°` (`X = 20.50 -> 32.50`) down to the low `23.40 mm` front deck over the ESP32-C3 and USB-C port.
- **Flush USB-C & M3 heads**: Sculpted `45°` front bay tapers to a `1.68 mm` wall at the `J1` mouth (`X = 52.65`) while keeping the top front lip uninterrupted (`Z_out_hi = 20.80`); `3.20 mm` counterbore recesses seat `M3 × 8 mm` socket-head cap screws completely flush.
- **Plastic volume cut ~48%**: `34,970.14 mm³` (`v1`) -> `18,242.74 mm³` (`v2`).

### Verified Mesh & Clearance Checks (`v2`, Blender 5.3 STL Re-Import)
- `treeminder_pcb_case_bottom_v2.stl`: `58.00 × 35.00 × 25.00 mm`, `z_min = 0.0000`, `1` component, `0` non-manifold / `0` boundary / `0` loose vertices, `10,530.12 mm³`.
- `treeminder_pcb_case_top_v2.stl`: `58.00 × 35.00 × 18.00 mm`, `z_min = 0.0000`, `1` component, `0` non-manifold / `0` boundary / `0` loose vertices, `7,712.62 mm³`.
- `treeminder_pcb_case_plate_v2.stl`: `58.00 × 81.00 × 25.00 mm`, `z_min = 0.0000`, `2` components, `0` non-manifold / `0` boundary / `0` loose vertices, `18,242.74 mm³`.
- Assembled `BottomLBody` (eroded `0.02 mm`) vs `TopLid` boolean intersect check: `0` overlapping vertices (`0.0000 mm³`).
- Electronics clearance check (`PCB`, `USB-C`, `ESP32-C3`, `J2 DuPont`, `SW1/SW2`, `Sensor Top`, `JST`): `0` collisions (`< 0.01 mm³`).
- Product preview renders: `preview_v2/showcase_v2_mounted_rim.png`, `preview_v2/showcase_v2_basin_probe.png`, `preview_v2/showcase_v2_exploded_internals.png` (`render_showcase_v2.py`).
