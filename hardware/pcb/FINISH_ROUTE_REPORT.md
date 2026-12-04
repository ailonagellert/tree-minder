> Superseded by `TOP_SIDE_RESULT.md`: U2 was restored to F.Cu and all 17 parts are now top-side.

# Finish Route Report

## Summary of Changes
Updated [`route_board.py`](route_board.py) and regenerated [`treeminder.kicad_pcb`](treeminder.kicad_pcb) while leaving `treeminder.kicad_sch` and `treeminder.net` untouched.

### Placement & Layer Updates
- **Fixed components preserved**: `C5` at `(108.00, 109.20)` on `F.Cu`, `U3` at `(113.50, 119.00)` on `F.Cu`, and `J2` at `(136.00, 111.50)` (`PinHeader_1x03_P2.54mm_Vertical`) remain at their exact footprints, placements, and pin coordinates.
- **`U2` (`ESP32-C3-WROOM-02`)**: Flipped idempotently to `B.Cu` at `(118.50, 114.50)` (`rot=180.0`) so its courtyard (`B.Courtyard`) does not collide with `U3` and `C5` on `F.Courtyard` while keeping the ESP32-C3 antenna inside the `[108.5..128.5, 101.0..107.5]` keepout on all copper layers.
- **`J1` (`USB-C`) & `R1`/`R2`**: Shifted `J1` by `+0.80 mm` in Y to `(103.20, 115.30)` (`rot=270.0`) and `R1`/`R2` to `y=122.20` to eliminate courtyard overlap between `J1` and `C5`.
- **`R4` & `R5`**: Moved to `(112.50, 116.10, 180.0)` and `(112.50, 114.60, 0.0)` on `F.Cu`, adjacent to `U3` and `U2`'s flipped USB pins (`13`/`14`), eliminating silkscreen overlap with `J2`.

### Routing & Zone Updates
- Rerouted `/USB_D+`, `/USB_D-`, `/USB_D+_MCU`, `/USB_D-_MCU`, `/USB_CC1`, `/USB_CC2`, `/USB_VBUS`, `/+3V3`, `/EN`, `/PROBE_AO`, `/BOOT_N`, and `/GND` ties with zero crossings, zero shorts, and clean pad/edge/hole clearances.
- Removed 1-layer-only vias on `U2` thermal pad 19 (`B.Cu`) that caused `via_dangling` warnings; retained the `B.Cu` 3x3 thermal pad grid inside the `B.Cu` `/GND` zone.
- Verified the antenna keepout `[108.5..128.5, 101.0..107.5]` contains no tracks, vias, pads, or copper pour.

## Final DRC Results
Command run:
```bash
kicad-cli pcb drc --output drc-final.rpt treeminder.kicad_pcb
```
Counts from [`drc-final.rpt`](drc-final.rpt):
- **DRC violations:** `0`
- **Unconnected pads:** `0`
- **Footprint errors:** `0`

## Caveats
- Because `U3` and `C5` have fixed `F.Cu` placements inside or overlapping `U2`'s original `F.Cu` footprint/courtyard on the 39 x 30 mm board, `U2` (`ESP32-C3-WROOM-02`) is mounted on the back side (`B.Cu`) while `J1`, `U3`, `C5`, `U1`, `SW1`, `SW2`, and passives remain on `F.Cu` (double-sided SMD assembly).
- `route_board.py` is idempotent and reproduces the final board state when run against `treeminder.kicad_pcb`.
