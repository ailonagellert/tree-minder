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

    # 2. Component placements (all components on F.Cu; J2 PTH counts as top-side)
    placements = {
        'U2':  (118.50, 114.50, 0.0),
        'J1':  (103.20, 115.30, 270.0),
        'J2':  (136.00, 111.50, 0.0),
        'U1':  (122.50, 127.30, 0.0),
        'SW1': (105.40, 127.30, 0.0),
        'SW2': (133.60, 127.30, 0.0),
        'R1':  (103.60, 122.90, 270.0),
        'R2':  (105.60, 122.90, 270.0),
        'R3':  (106.00, 106.20, 270.0),
        'R4':  (130.50, 116.10, 0.0),
        'R5':  (130.50, 114.60, 0.0),
        'C1':  (117.50, 123.10, 0.0),
        'C2':  (123.00, 123.10, 0.0),
        'C3':  (131.50, 123.10, 0.0),
        'C4':  (104.50, 102.50, 0.0),
        'C5':  (106.00, 108.50, 180.0),
        'U3':  (113.50, 127.00, 0.0),
    }
    u2 = board.FindFootprintByReference('U2')
    if u2 is None:
        raise ValueError('Footprint missing: U2')
    if u2.IsFlipped():
        u2.Flip(u2.GetPosition(), False)

    for ref, (x, y, rot) in placements.items():
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            raise ValueError(f'Footprint missing: {ref}')
        if fp.IsFlipped():
            fp.Flip(fp.GetPosition(), False)
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)

    # Clean silkscreen reference positions to avoid overlaps/clipping/copper
    ref_positions = {
        'U2':  (113.00, 122.90, 0.0),
        'J1':  (103.00, 109.20, 0.0),
        'J2':  (136.00, 108.80, 0.0),
        'C5':  (106.00, 110.00, 0.0),
        'U3':  (113.50, 124.20, 0.0),
        'U1':  (122.50, 124.80, 0.0),
        'SW1': (108.80, 124.50, 0.0),
        'SW2': (136.00, 124.50, 0.0),
        'R1':  (101.80, 122.90, 0.0),
        'R2':  (107.40, 122.90, 0.0),
        'R3':  (103.60, 106.20, 0.0),
        'R4':  (130.50, 117.60, 0.0),
        'R5':  (130.50, 113.10, 0.0),
        'C1':  (117.50, 124.80, 0.0),
        'C2':  (126.50, 123.10, 0.0),
        'C3':  (131.50, 121.40, 0.0),
        'C4':  (104.50, 100.80, 0.0),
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

    # --- /USB_D+ (J1.A6=106.88,115.05, J1.B6=106.88,116.05 -> U3.3=112.362,127.95, R5.2=131.01,114.60) ---
    add_track(board, '/USB_D+', F, 0.22, [(106.88, 115.05), (105.60, 115.05), (104.80, 115.55)])
    add_track(board, '/USB_D+', F, 0.22, [(106.88, 116.05), (105.60, 116.05), (104.80, 115.55)])
    add_via(board, '/USB_D+', 104.80, 115.55)
    add_track(board, '/USB_D+', B, SIG, [(104.80, 115.55), (104.80, 128.00), (110.70, 128.00)])
    add_via(board, '/USB_D+', 110.70, 128.00)
    add_track(board, '/USB_D+', F, SIG, [(110.70, 128.00), (112.362, 127.95)])
    add_track(board, '/USB_D+', B, SIG, [
        (110.70, 128.00), (110.70, 128.80), (126.80, 128.80), (132.70, 122.90), (132.70, 114.60)
    ])
    add_via(board, '/USB_D+', 132.70, 114.60)
    add_track(board, '/USB_D+', F, SIG, [(132.70, 114.60), (131.01, 114.60)])

    # --- /USB_D+_MCU (R5.1=129.99,114.60 -> U2.14=127.25,114.60 on F.Cu) ---
    add_track(board, '/USB_D+_MCU', F, SIG, [(129.99, 114.60), (127.25, 114.60)])

    # --- /USB_D- (J1.B7=106.88,114.55, J1.A7=106.88,115.55 -> U3.1=112.362,126.05, R4.2=131.01,116.10) ---
    add_track(board, '/USB_D-', F, 0.22, [(106.88, 114.55), (108.35, 114.55), (108.35, 115.05)])
    add_track(board, '/USB_D-', F, 0.22, [(106.88, 115.55), (108.35, 115.55), (108.35, 115.05)])
    add_via(board, '/USB_D-', 108.35, 115.05)
    add_track(board, '/USB_D-', B, SIG, [
        (108.35, 115.05), (110.80, 115.05), (110.80, 126.05)
    ])
    add_via(board, '/USB_D-', 110.80, 126.05)
    add_track(board, '/USB_D-', F, SIG, [(110.80, 126.05), (112.362, 126.05)])
    add_track(board, '/USB_D-', B, SIG, [
        (110.80, 126.05), (110.80, 124.20), (129.50, 124.20), (131.90, 121.80), (131.90, 116.10)
    ])
    add_via(board, '/USB_D-', 131.90, 116.10)
    add_track(board, '/USB_D-', F, SIG, [(131.90, 116.10), (131.01, 116.10)])

    # --- /USB_D-_MCU (R4.1=129.99,116.10 -> U2.13=127.25,116.10 on F.Cu) ---
    add_track(board, '/USB_D-_MCU', F, SIG, [(129.99, 116.10), (127.25, 116.10)])

    # --- /USB_CC1 (J1.A5=106.88,114.05 -> R1.1=103.60,122.39) ---
    add_track(board, '/USB_CC1', F, 0.22, [(106.88, 114.05), (103.60, 114.05)])
    add_via(board, '/USB_CC1', 103.60, 114.05)
    add_track(board, '/USB_CC1', B, SIG, [(103.60, 114.05), (103.60, 121.50)])
    add_via(board, '/USB_CC1', 103.60, 121.50)
    add_track(board, '/USB_CC1', F, SIG, [(103.60, 121.50), (103.60, 122.39)])

    # --- /USB_CC2 (J1.B5=106.88,117.05 -> R2.1=105.60,122.39) ---
    add_track(board, '/USB_CC2', F, 0.22, [(106.88, 117.05), (104.35, 117.05)])
    add_track(board, '/USB_CC2', F, SIG, [(104.35, 117.05), (104.35, 121.50), (105.60, 121.50), (105.60, 122.39)])

    # --- /USB_VBUS (J1.A4/B9=106.88,112.90, J1.A9/B4=106.88,117.70, C4.1=103.725,102.50, C1.1=116.725,123.10, U3.5=114.638,127.00, U1.1/U1.3) ---
    add_track(board, '/USB_VBUS', F, 0.30, [(106.88, 112.90), (107.80, 112.90)])
    add_via(board, '/USB_VBUS', 107.80, 112.90)
    # Connect J1 top/bot VBUS on B.Cu along x=107.00 (clears J1 NPTH and /USB_D- via)
    add_track(board, '/USB_VBUS', B, PWR, [
        (107.80, 112.90), (107.00, 112.90), (107.00, 117.70), (107.90, 117.70)
    ])
    # J1 VBUS top to C4.1 on B.Cu along x=104.20 (between J1.S1 columns, y=113.30 clears J1 NPTH)
    add_track(board, '/USB_VBUS', B, PWR, [
        (107.00, 113.30), (104.20, 113.30), (104.20, 104.00), (103.725, 104.00)
    ])
    add_via(board, '/USB_VBUS', 103.725, 104.00)
    add_track(board, '/USB_VBUS', F, PWR, [(103.725, 104.00), (103.725, 102.50)])
    # J1 VBUS bot -> C1.1 on F.Cu
    add_track(board, '/USB_VBUS', F, PWR, [
        (106.88, 117.70), (107.90, 117.70), (107.90, 122.20), (116.725, 122.20), (116.725, 123.10)
    ])
    add_via(board, '/USB_VBUS', 107.90, 117.70)
    # C1.1 -> U3.5 on F.Cu
    add_track(board, '/USB_VBUS', F, 0.35, [
        (116.725, 123.10), (115.85, 123.10), (115.85, 127.00), (114.638, 127.00)
    ])
    # C1.1 -> U1.1 -> U1.3 on F.Cu
    add_track(board, '/USB_VBUS', F, PWR, [
        (116.725, 123.10), (116.725, 125.00), (119.50, 125.00), (120.85, 126.35), (121.362, 126.35)
    ])
    add_track(board, '/USB_VBUS', F, 0.30, [
        (121.362, 126.35), (119.80, 126.35), (119.80, 128.25), (121.362, 128.25)
    ])

    # --- /+3V3 (U1.5=123.638,126.35, C2.1=122.225,123.10, C3.1=130.725,123.10, J2.2=136.00,114.04, U2.1=109.75,108.60, R3.1=106.00,105.69) ---
    add_track(board, '/+3V3', F, PWR, [(123.638, 126.35), (122.225, 124.94), (122.225, 123.10)])
    # C2.1 -> C3.1 on B.Cu along y=121.00
    add_track(board, '/+3V3', F, PWR, [(122.225, 123.10), (122.225, 121.00)])
    add_via(board, '/+3V3', 122.225, 121.00)
    add_track(board, '/+3V3', B, PWR, [(122.225, 121.00), (130.725, 121.00)])
    add_via(board, '/+3V3', 130.725, 121.00)
    add_track(board, '/+3V3', F, PWR, [(130.725, 121.00), (130.725, 123.10)])
    # C3.1 -> J2.2 on F.Cu, then up to y=108.60 and across B.Cu to U2.1 and R3.1
    add_track(board, '/+3V3', F, PWR, [
        (130.725, 123.10), (130.725, 121.00), (133.90, 121.00), (133.90, 114.04), (136.00, 114.04)
    ])
    add_track(board, '/+3V3', F, PWR, [(133.90, 114.04), (133.90, 108.60), (132.00, 108.60)])
    add_via(board, '/+3V3', 132.00, 108.60)
    add_track(board, '/+3V3', B, PWR, [(132.00, 108.60), (108.40, 108.60)])
    add_via(board, '/+3V3', 108.40, 108.60)
    add_track(board, '/+3V3', F, PWR, [(108.40, 108.60), (109.75, 108.60)])
    add_track(board, '/+3V3', B, SIG, [(108.40, 108.60), (107.60, 108.60), (107.60, 105.69)])
    add_via(board, '/+3V3', 107.60, 105.69)
    add_track(board, '/+3V3', F, SIG, [(107.60, 105.69), (106.00, 105.69)])

    # --- /EN (U2.2=109.75,110.10, C5.1=106.48,108.50, R3.2=106.00,106.71, SW1.1=101.525,127.30) ---
    add_track(board, '/EN', F, SIG, [(106.00, 106.71), (106.48, 107.19), (106.48, 108.50)])
    add_track(board, '/EN', F, SIG, [(106.48, 108.50), (108.08, 110.10), (109.75, 110.10)])
    add_track(board, '/EN', F, 0.22, [
        (106.00, 106.71), (100.80, 106.71), (100.80, 127.30), (101.525, 127.30)
    ])

    # --- /PROBE_AO (U2.3=109.75,111.60 -> J2.3=136.00,116.58) ---
    add_track(board, '/PROBE_AO', F, SIG, [(109.75, 111.60), (108.40, 111.60)])
    add_via(board, '/PROBE_AO', 108.40, 111.60)
    add_track(board, '/PROBE_AO', B, SIG, [
        (108.40, 111.60), (133.50, 111.60), (133.50, 116.58), (136.00, 116.58)
    ])

    # --- /BOOT_N (U2.18=127.25,108.60 -> SW2.1=129.725,127.30) ---
    add_track(board, '/BOOT_N', F, SIG, [
        (127.25, 108.60), (130.00, 108.60), (130.00, 112.80)
    ])
    add_via(board, '/BOOT_N', 130.00, 112.80)
    add_track(board, '/BOOT_N', B, SIG, [(130.00, 112.80), (130.00, 118.00)])
    add_via(board, '/BOOT_N', 130.00, 118.00)
    add_track(board, '/BOOT_N', F, SIG, [
        (130.00, 118.00), (129.40, 118.60), (129.40, 127.30), (129.725, 127.30)
    ])

    # --- /GND ties & stitching vias ---
    # C4.2 (105.275, 102.50) & C5.2 (105.52, 108.50) -> B.Cu GND zone
    add_track(board, '/GND', F, 0.30, [(105.275, 102.50), (105.275, 104.00)])
    add_via(board, '/GND', 105.275, 104.00)
    add_track(board, '/GND', B, 0.35, [(105.275, 104.00), (105.275, 108.00)])
    add_track(board, '/GND', F, 0.30, [(105.52, 108.50), (105.52, 109.30)])
    add_via(board, '/GND', 105.52, 109.30)

    # J1 SMD GND pads A1/B12 (106.88, 112.10) and A12/B1 (106.88, 118.50) to S1 PTH pads
    add_track(board, '/GND', F, 0.35, [(106.88, 112.10), (106.305, 110.98)])
    add_track(board, '/GND', F, 0.35, [(106.88, 118.50), (106.305, 119.62)])

    # U2.9 (109.75, 120.60) -> via (112.00, 120.60)
    add_track(board, '/GND', F, 0.35, [(109.75, 120.60), (112.00, 120.60)])
    add_via(board, '/GND', 112.00, 120.60)

    # U2 thermal pad 19 on F.Cu (3x3 grid at x=[118.36, 119.41, 120.56], y=[113.70, 114.80, 115.90])
    add_track(board, '/GND', F, 0.50, [(118.36, 113.70), (120.56, 113.70)])
    add_track(board, '/GND', F, 0.50, [(118.36, 114.80), (120.56, 114.80)])
    add_track(board, '/GND', F, 0.50, [(118.36, 115.90), (120.56, 115.90)])
    add_track(board, '/GND', F, 0.50, [(118.36, 113.70), (118.36, 115.90)])
    add_track(board, '/GND', F, 0.50, [(119.41, 113.70), (119.41, 115.90)])
    add_track(board, '/GND', F, 0.50, [(120.56, 113.70), (120.56, 115.90)])
    add_track(board, '/GND', F, 0.50, [(117.30, 114.80), (121.60, 114.80)])
    add_via(board, '/GND', 117.30, 114.80)
    add_via(board, '/GND', 121.60, 114.80)

    # GND vias for F.Cu GND pads -> B.Cu GND plane
    gnd_ties = [
        ((121.362, 127.30), (122.50, 127.30)),  # U1.2 (via under SOT23 body)
        ((112.362, 127.00), (113.40, 127.00)),  # U3.2 (via under SOT23 body)
        ((109.275, 127.30), (109.275, 125.70)), # SW1.2
        ((137.475, 127.30), (137.475, 125.70)), # SW2.2
        ((103.60, 123.41), (103.60, 124.30)),   # R1.2
        ((105.60, 123.41), (105.60, 124.30)),   # R2.2
        ((118.275, 123.10), (119.50, 123.10)),  # C1.2
        ((123.775, 123.10), (125.00, 123.10)),  # C2.2
        ((132.275, 123.10), (134.00, 123.10)),  # C3.2
    ]
    for (px, py), (vx, vy) in gnd_ties:
        add_track(board, '/GND', F, 0.35, [(px, py), (vx, vy)])
        add_via(board, '/GND', vx, vy)

    # 5. Fill all zones
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    pcbnew.SaveBoard(str(PCB_PATH), board)
    print('Saved and filled:', PCB_PATH)


if __name__ == '__main__':
    main()
