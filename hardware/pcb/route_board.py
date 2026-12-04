#!/usr/bin/env python3
"""Update placement, keepout, routing, vias, silkscreen, and zone fill for treeminder.kicad_pcb."""
from __future__ import annotations
import pathlib
import pcbnew

ROOT = pathlib.Path(__file__).resolve().parent
PCB_PATH = ROOT / 'treeminder.kicad_pcb'

MM = pcbnew.FromMM


def pt(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(MM(x), MM(y))


def add_track(board: pcbnew.BOARD, net_name: str, layer: int, width_mm: float, pts: list[tuple[float, float]]):
    net = board.FindNet(net_name)
    if net is None:
        raise ValueError(f'Net not found: {net_name}')
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if abs(x0 - x1) < 1e-6 and abs(y0 - y1) < 1e-6:
            continue
        trk = pcbnew.PCB_TRACK(board)
        trk.SetNet(net)
        trk.SetLayer(layer)
        trk.SetWidth(MM(width_mm))
        trk.SetStart(pt(x0, y0))
        trk.SetEnd(pt(x1, y1))
        board.Add(trk)


def add_via(board: pcbnew.BOARD, net_name: str, x: float, y: float, dia_mm: float = 0.60, drill_mm: float = 0.30):
    net = board.FindNet(net_name)
    if net is None:
        raise ValueError(f'Net not found: {net_name}')
    via = pcbnew.PCB_VIA(board)
    via.SetNet(net)
    via.SetViaType(pcbnew.VIATYPE_THROUGH)
    via.SetPosition(pt(x, y))
    via.SetWidth(MM(dia_mm))
    via.SetDrill(MM(drill_mm))
    board.Add(via)


def set_board_outline(board: pcbnew.BOARD, x0=100.0, y0=100.0, x1=139.0, y1=130.0):
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    edge_segs = [d for d in board.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
    if len(edge_segs) == 4:
        for seg, ((ax, ay), (bx, by)) in zip(edge_segs, zip(corners, corners[1:])):
            seg.SetStart(pt(ax, ay))
            seg.SetEnd(pt(bx, by))
            seg.SetWidth(MM(0.1))
    else:
        for (ax, ay), (bx, by) in zip(corners, corners[1:]):
            seg = pcbnew.PCB_SHAPE(board)
            seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
            seg.SetStart(pt(ax, ay))
            seg.SetEnd(pt(bx, by))
            seg.SetLayer(pcbnew.Edge_Cuts)
            seg.SetWidth(MM(0.1))
            board.Add(seg)


def set_zones(board: pcbnew.BOARD):
    keepout = None
    gnd_zone = None
    for z in board.Zones():
        if z.GetIsRuleArea():
            keepout = z
        elif z.GetNetname() == '/GND':
            gnd_zone = z

    if keepout is None:
        keepout = pcbnew.ZONE(board)
        board.Add(keepout)
    keepout.SetIsRuleArea(True)
    keepout.SetLayerSet(pcbnew.LSET.AllCuMask())
    keepout.SetDoNotAllowCopperPour(True)
    keepout.SetDoNotAllowTracks(True)
    keepout.SetDoNotAllowVias(True)
    keepout.SetDoNotAllowPads(True)
    # Keepout rule area on board must allow U2 itself; U2's internal keepout
    # zone already disallows other footprints, while tracks/vias/pads/pour stay blocked.
    keepout.SetDoNotAllowFootprints(False)
    keepout.SetZoneName('ESP32-C3 antenna keepout')
    kpoly = keepout.Outline()
    kpoly.RemoveAllContours()
    kpoly.NewOutline()
    for x, y in [(108.5, 101.0), (128.5, 101.0), (128.5, 107.5), (108.5, 107.5)]:
        kpoly.Append(MM(x), MM(y))

    if gnd_zone is None:
        gnd_zone = pcbnew.ZONE(board)
        board.Add(gnd_zone)
    gnd_zone.SetLayer(pcbnew.B_Cu)
    gnd_zone.SetNet(board.FindNet('/GND'))
    gnd_zone.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    gnd_zone.SetThermalReliefGap(MM(0.25))
    gnd_zone.SetThermalReliefSpokeWidth(MM(0.30))
    gnd_zone.SetMinThickness(MM(0.20))
    gnd_zone.SetLocalClearance(MM(0.20))
    gpoly = gnd_zone.Outline()
    gpoly.RemoveAllContours()
    gpoly.NewOutline()
    for x, y in [(100.5, 107.5), (138.5, 107.5), (138.5, 129.5), (100.5, 129.5)]:
        gpoly.Append(MM(x), MM(y))


def main():
    board = pcbnew.LoadBoard(str(PCB_PATH))

    for t in list(board.GetTracks()):
        board.Delete(t)

    # 1. Board outline: 39 x 30 mm, (100,100) to (139,130)
    set_board_outline(board, 100.0, 100.0, 139.0, 130.0)

    # 2. Component placements (no netlist/pin changes)
    # C5, U3, and J2 placements/footprints are fixed per specification.
    # U2 is placed on B.Cu so its courtyard does not collide with U3/C5 on F.Cu.
    placements = {
        'U2':  (118.50, 114.50, 180.0),
        'J1':  (103.20, 115.30, 270.0),
        'J2':  (136.00, 111.50, 0.0),
        'U1':  (119.50, 127.30, 0.0),
        'SW1': (106.50, 127.30, 0.0),
        'SW2': (132.50, 127.30, 0.0),
        'R1':  (103.60, 122.20, 270.0),
        'R2':  (105.60, 122.20, 270.0),
        'R3':  (106.50, 107.50, 270.0),
        'R4':  (112.50, 116.10, 180.0),
        'R5':  (112.50, 114.60, 0.0),
        'C1':  (115.00, 123.20, 0.0),
        'C2':  (123.00, 123.20, 0.0),
        'C3':  (131.50, 123.20, 0.0),
        'C4':  (104.50, 104.50, 0.0),
        'C5':  (108.00, 109.20, 0.0),
        'U3':  (113.50, 119.00, 0.0),
    }
    u2 = board.FindFootprintByReference('U2')
    if u2 is None:
        raise ValueError('Footprint missing: U2')
    if not u2.IsFlipped():
        u2.Flip(u2.GetPosition(), False)

    for ref, (x, y, rot) in placements.items():
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            raise ValueError(f'Footprint missing: {ref}')
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)

    # Clean silkscreen reference positions to avoid overlaps/clipping
    ref_positions = {
        'U2':  (118.50, 120.50, 0.0),
        'J1':  (103.20, 109.20, 0.0),
        'J2':  (136.00, 108.80, 0.0),
        'C5':  (109.90, 109.20, 0.0),
        'U3':  (113.50, 121.40, 0.0),
        'U1':  (119.50, 124.80, 0.0),
        'SW1': (112.80, 127.30, 0.0),
        'SW2': (125.80, 127.30, 0.0),
        'R1':  (101.70, 122.20, 0.0),
        'R2':  (107.30, 122.20, 0.0),
        'R3':  (104.60, 107.50, 0.0),
        'R4':  (115.30, 116.10, 0.0),
        'R5':  (115.30, 114.60, 0.0),
        'C1':  (115.00, 124.80, 0.0),
        'C2':  (123.00, 124.80, 0.0),
        'C3':  (131.50, 124.80, 0.0),
        'C4':  (104.50, 102.60, 0.0),
    }
    for ref, (rx, ry, rrot) in ref_positions.items():
        fp = board.FindFootprintByReference(ref)
        rtxt = fp.Reference()
        rtxt.SetPosition(pt(rx, ry))
        rtxt.SetTextAngleDegrees(rrot)
        rtxt.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
        rtxt.SetTextThickness(MM(0.12))

    # 3. Zones (antenna keepout + B.Cu GND)
    set_zones(board)

    # 4. Routing
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    SIG = 0.25
    PWR = 0.40

    # --- /USB_D+ (J1.A6=106.88,115.05, J1.B6=106.88,116.05 -> U3.3=112.362,119.95, R5.2=113.01,114.60) ---
    add_track(board, '/USB_D+', F, 0.22, [(106.88, 115.05), (105.60, 115.05), (104.80, 115.55)])
    add_track(board, '/USB_D+', F, 0.22, [(106.88, 116.05), (105.60, 116.05), (104.80, 115.55)])
    add_via(board, '/USB_D+', 104.80, 115.55)
    add_track(board, '/USB_D+', B, SIG, [(104.80, 115.55), (104.80, 121.60), (107.00, 121.60)])
    add_via(board, '/USB_D+', 107.00, 121.60)
    add_track(board, '/USB_D+', F, SIG, [(107.00, 121.60), (111.20, 121.60)])
    add_via(board, '/USB_D+', 111.20, 121.60)
    add_track(board, '/USB_D+', F, SIG, [(111.20, 121.60), (111.20, 119.95), (112.362, 119.95)])
    add_track(board, '/USB_D+', B, SIG, [(111.20, 121.60), (114.30, 121.60), (114.30, 114.60)])
    add_via(board, '/USB_D+', 114.30, 114.60)
    add_track(board, '/USB_D+', F, SIG, [(114.30, 114.60), (113.01, 114.60)])

    # --- /USB_D+_MCU (R5.1=111.99,114.60 -> U2.14=109.75,114.60 on B.Cu) ---
    add_track(board, '/USB_D+_MCU', F, SIG, [(111.99, 114.60), (111.20, 114.60)])
    add_via(board, '/USB_D+_MCU', 111.20, 114.60)
    add_track(board, '/USB_D+_MCU', B, SIG, [(111.20, 114.60), (109.75, 114.60)])

    # --- /USB_D- (J1.B7=106.88,114.55, J1.A7=106.88,115.55 -> R4.2=111.99,116.10, U3.1=112.362,118.05) ---
    add_track(board, '/USB_D-', F, 0.22, [(106.88, 114.55), (108.25, 114.55), (108.25, 115.05)])
    add_track(board, '/USB_D-', F, 0.22, [(106.88, 115.55), (108.25, 115.55), (108.25, 115.05)])
    add_track(board, '/USB_D-', F, SIG, [
        (108.25, 115.05), (110.20, 115.05), (110.20, 118.05), (112.362, 118.05)
    ])
    add_track(board, '/USB_D-', F, SIG, [(110.20, 116.10), (111.99, 116.10)])

    # --- /USB_D-_MCU (R4.1=113.01,116.10 -> U2.13=109.75,116.10 on B.Cu) ---
    add_track(board, '/USB_D-_MCU', F, SIG, [(113.01, 116.10), (113.30, 116.10), (113.30, 116.80)])
    add_via(board, '/USB_D-_MCU', 113.30, 116.80)
    add_track(board, '/USB_D-_MCU', B, SIG, [(113.30, 116.80), (111.50, 116.80), (110.80, 116.10), (109.75, 116.10)])

    # --- /USB_CC1 (J1.A5=106.88,114.05 -> R1.1=103.60,121.69) ---
    add_track(board, '/USB_CC1', F, 0.22, [(106.88, 114.05), (103.60, 114.05)])
    add_via(board, '/USB_CC1', 103.60, 114.05)
    add_track(board, '/USB_CC1', B, SIG, [(103.60, 114.05), (103.60, 120.85)])
    add_via(board, '/USB_CC1', 103.60, 120.85)
    add_track(board, '/USB_CC1', F, SIG, [(103.60, 120.85), (103.60, 121.69)])

    # --- /USB_CC2 (J1.B5=106.88,117.05 -> R2.1=105.60,121.69) ---
    add_track(board, '/USB_CC2', F, 0.22, [(106.88, 117.05), (104.35, 117.05)])
    add_track(board, '/USB_CC2', F, SIG, [(104.35, 117.05), (104.35, 120.85), (105.60, 120.85), (105.60, 121.69)])

    # --- /USB_VBUS (J1.A4/B9=106.88,112.90, J1.A9/B4=106.88,117.70, C4.1=103.725,104.50, U3.5=114.638,119.00, C1.1=114.225,123.20, U1.1/U1.3) ---
    add_track(board, '/USB_VBUS', F, 0.30, [(106.88, 112.90), (108.00, 112.90)])
    add_via(board, '/USB_VBUS', 108.00, 112.90)
    add_track(board, '/USB_VBUS', F, 0.30, [(106.88, 117.70), (108.00, 117.70)])
    add_via(board, '/USB_VBUS', 108.00, 117.70)
    # Connect top/bot J1 VBUS and C4.1 on B.Cu along x=108.00 (clears S1<=107.355 and U2>=109.00)
    add_track(board, '/USB_VBUS', B, PWR, [
        (108.00, 112.90), (108.00, 105.80), (103.725, 105.80)
    ])
    add_via(board, '/USB_VBUS', 103.725, 105.80)
    add_track(board, '/USB_VBUS', F, PWR, [(103.725, 105.80), (103.725, 104.50)])
    add_track(board, '/USB_VBUS', B, PWR, [
        (108.00, 112.90), (108.00, 117.70), (108.00, 122.70), (113.30, 122.70)
    ])
    add_via(board, '/USB_VBUS', 113.30, 122.70)
    add_track(board, '/USB_VBUS', F, PWR, [(113.30, 122.70), (114.225, 123.20)])
    # C1.1 -> U3.5 on F.Cu
    add_track(board, '/USB_VBUS', F, 0.35, [
        (114.225, 123.20), (114.225, 121.40), (116.20, 121.40), (116.20, 119.00), (114.638, 119.00)
    ])
    # C1.1 -> U1.1 -> U1.3 on F.Cu
    add_track(board, '/USB_VBUS', F, PWR, [(114.225, 123.20), (114.225, 125.00), (115.58, 126.35), (118.362, 126.35)])
    add_track(board, '/USB_VBUS', F, 0.30, [(118.362, 126.35), (116.70, 126.35), (116.70, 128.25), (118.362, 128.25)])

    # --- /+3V3 (U1.5=120.638,126.35, C2.1=122.225,123.20, C3.1=130.725,123.20, J2.2=136.00,114.04, U2.1=127.25,108.60, R3.1=106.50,106.99) ---
    add_track(board, '/+3V3', F, PWR, [(120.638, 126.35), (122.225, 126.35), (122.225, 123.20)])
    add_track(board, '/+3V3', F, PWR, [(122.225, 123.20), (122.225, 124.30), (129.60, 124.30), (130.725, 123.20)])
    add_track(board, '/+3V3', F, PWR, [
        (130.725, 123.20), (130.725, 121.00), (133.80, 121.00), (133.80, 114.04), (136.00, 114.04)
    ])
    add_track(board, '/+3V3', F, PWR, [(133.80, 114.04), (133.80, 108.60), (129.00, 108.60)])
    add_via(board, '/+3V3', 129.00, 108.60)
    add_track(board, '/+3V3', B, PWR, [(129.00, 108.60), (127.25, 108.60)])
    # Bridge +3V3 across F.Cu below antenna keepout (y=108.15) to R3.1
    add_track(board, '/+3V3', F, SIG, [
        (129.00, 108.60), (128.55, 108.15), (107.70, 108.15), (107.70, 106.99), (106.50, 106.99)
    ])

    # --- /EN (U2.2=127.25,110.10, C5.1=107.52,109.20, R3.2=106.50,108.01, SW1.1=102.625,127.30) ---
    add_track(board, '/EN', F, SIG, [(106.50, 108.01), (106.50, 109.20), (107.52, 109.20)])
    add_track(board, '/EN', F, SIG, [
        (106.50, 109.20), (105.00, 109.20), (100.80, 109.20), (100.80, 127.30), (102.625, 127.30)
    ])
    add_track(board, '/EN', F, SIG, [
        (107.52, 109.20), (107.52, 109.90), (108.40, 110.78), (108.40, 111.80),
        (125.00, 111.80), (125.00, 110.10), (125.50, 110.10)
    ])
    add_via(board, '/EN', 125.50, 110.10)
    add_track(board, '/EN', B, SIG, [(125.50, 110.10), (127.25, 110.10)])

    # --- /PROBE_AO (U2.3=127.25,111.60 on B.Cu -> J2.3=136.00,116.58) ---
    add_track(board, '/PROBE_AO', B, SIG, [
        (127.25, 111.60), (132.50, 111.60), (132.50, 116.58), (136.00, 116.58)
    ])

    # --- /BOOT_N (U2.18=109.75,108.60 on B.Cu -> SW2.1=128.625,127.30) ---
    add_track(board, '/BOOT_N', B, SIG, [
        (109.75, 108.60), (122.00, 108.60), (122.00, 125.00), (128.625, 125.00), (128.625, 125.60)
    ])
    add_via(board, '/BOOT_N', 128.625, 125.60)
    add_track(board, '/BOOT_N', F, SIG, [(128.625, 125.60), (128.625, 127.30)])

    # --- /GND ties & stitching vias ---
    # C5.2 (108.48, 109.20) -> via at (111.20, 109.80)
    add_track(board, '/GND', F, 0.30, [(108.48, 109.20), (110.60, 109.20), (111.20, 109.80)])
    add_via(board, '/GND', 111.20, 109.80)

    # U3.2 (112.362, 119.00) -> via at (111.10, 119.00)
    add_track(board, '/GND', F, 0.30, [(112.362, 119.00), (111.10, 119.00)])
    add_via(board, '/GND', 111.10, 119.00)

    # J1 SMD GND pads A1/B12 (106.88, 112.10) and A12/B1 (106.88, 118.50) to S1 PTH pads
    add_track(board, '/GND', F, 0.35, [(106.88, 112.10), (106.305, 110.98)])
    add_track(board, '/GND', F, 0.35, [(106.88, 118.50), (106.305, 119.62)])

    # U2 thermal pad 19 on B.Cu (3x3 grid at x=[116.44, 117.59, 118.64], y=[113.70, 114.80, 115.90])
    add_track(board, '/GND', B, 0.50, [(116.44, 113.70), (118.64, 113.70)])
    add_track(board, '/GND', B, 0.50, [(116.44, 114.80), (118.64, 114.80)])
    add_track(board, '/GND', B, 0.50, [(116.44, 115.90), (118.64, 115.90)])
    add_track(board, '/GND', B, 0.50, [(116.44, 113.70), (116.44, 115.90)])
    add_track(board, '/GND', B, 0.50, [(117.59, 113.70), (117.59, 115.90)])
    add_track(board, '/GND', B, 0.50, [(118.64, 113.70), (118.64, 115.90)])

    # GND vias for F.Cu GND pads -> B.Cu GND plane
    gnd_ties = [
        ((118.362, 127.30), (119.50, 127.30)),  # U1.2 (via under SOT23 body)
        ((110.375, 127.30), (110.375, 125.70)), # SW1.2
        ((136.375, 127.30), (136.375, 125.70)), # SW2.2
        ((103.60, 122.71), (103.60, 123.70)),   # R1.2
        ((105.60, 122.71), (105.60, 123.70)),   # R2.2
        ((115.775, 123.20), (117.00, 123.20)),  # C1.2
        ((123.775, 123.20), (125.00, 123.20)),  # C2.2
        ((132.275, 123.20), (132.275, 124.50)), # C3.2
    ]
    for (px, py), (vx, vy) in gnd_ties:
        add_track(board, '/GND', F, 0.35, [(px, py), (vx, vy)])
        add_via(board, '/GND', vx, vy)

    # C4.2 (105.275, 104.50) sits above y=107.5 (B.Cu GND zone top edge), route down into B.Cu zone
    add_track(board, '/GND', F, 0.35, [(105.275, 104.50), (105.275, 108.00)])
    add_via(board, '/GND', 105.275, 108.00)

    # 5. Fill all zones
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    pcbnew.SaveBoard(str(PCB_PATH), board)
    print('Saved and filled:', PCB_PATH)


if __name__ == '__main__':
    main()
