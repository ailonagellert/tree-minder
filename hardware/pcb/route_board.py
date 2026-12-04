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
    placements = {
        'U2':  (118.50, 114.50, 0.0),
        'J1':  (103.20, 114.50, 270.0),
        'J2':  (132.00, 111.50, 90.0),
        'U1':  (119.50, 127.30, 0.0),
        'SW1': (106.50, 127.30, 0.0),
        'SW2': (132.50, 127.30, 0.0),
        'R1':  (103.60, 122.00, 270.0),
        'R2':  (105.60, 122.00, 270.0),
        'R3':  (106.50, 107.50, 270.0),
        'R4':  (131.00, 116.10, 0.0),
        'R5':  (131.00, 114.60, 0.0),
        'C1':  (115.00, 123.20, 0.0),
        'C2':  (123.00, 123.20, 0.0),
        'C3':  (131.50, 123.20, 0.0),
        'C4':  (104.50, 104.50, 0.0),
    }
    for ref, (x, y, rot) in placements.items():
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            raise ValueError(f'Footprint missing: {ref}')
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)

    # Clean silkscreen reference positions to avoid overlaps/clipping
    ref_positions = {
        'U2':  (110.20, 123.60, 0.0),
        'J1':  (103.20, 108.80, 0.0),
        'J2':  (136.00, 103.80, 0.0),
        'U1':  (119.50, 124.80, 0.0),
        'SW1': (112.80, 127.30, 0.0),
        'SW2': (125.80, 127.30, 0.0),
        'R1':  (101.70, 122.00, 0.0),
        'R2':  (107.10, 122.00, 0.0),
        'R3':  (104.60, 107.50, 0.0),
        'R4':  (134.00, 116.50, 0.0),
        'R5':  (134.00, 114.60, 0.0),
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

    # --- /USB_D+ (J1.A6=114.25, J1.B6=115.25 -> R5.2=131.51,114.60) ---
    add_track(board, '/USB_D+', F, SIG, [(106.88, 114.25), (105.60, 114.25), (105.10, 114.75)])
    add_track(board, '/USB_D+', F, SIG, [(106.88, 115.25), (105.60, 115.25), (105.10, 114.75)])
    add_via(board, '/USB_D+', 105.10, 114.75)
    add_track(board, '/USB_D+', B, SIG, [
        (105.10, 114.75), (104.40, 115.45), (104.40, 120.40), (105.10, 121.10),
        (133.40, 121.10), (133.40, 114.60)
    ])
    add_via(board, '/USB_D+', 133.40, 114.60)
    add_track(board, '/USB_D+', F, SIG, [(133.40, 114.60), (131.51, 114.60)])

    # --- /USB_D+_MCU (R5.1=130.49,114.60 -> U2.14=127.25,114.60) ---
    add_track(board, '/USB_D+_MCU', F, SIG, [(130.49, 114.60), (127.25, 114.60)])

    # --- /USB_D- (J1.B7=113.75, J1.A7=114.75 -> R4.2=131.51,116.10) ---
    add_track(board, '/USB_D-', F, SIG, [(106.88, 113.75), (108.23, 113.75), (108.23, 114.75)])
    add_track(board, '/USB_D-', F, SIG, [(106.88, 114.75), (108.23, 114.75)])
    add_via(board, '/USB_D-', 108.23, 114.75)
    add_track(board, '/USB_D-', B, SIG, [
        (108.23, 114.75), (109.20, 115.72), (109.20, 120.50), (131.90, 120.50), (132.40, 120.00)
    ])
    add_via(board, '/USB_D-', 132.40, 120.00)
    add_track(board, '/USB_D-', F, SIG, [(132.40, 120.00), (132.40, 116.10), (131.51, 116.10)])

    # --- /USB_D-_MCU (R4.1=130.49,116.10 -> U2.13=127.25,116.10) ---
    add_track(board, '/USB_D-_MCU', F, SIG, [(130.49, 116.10), (127.25, 116.10)])

    # --- /USB_CC1 (J1.A5=106.88,113.25 -> R1.1=103.60,121.49) ---
    add_track(board, '/USB_CC1', F, SIG, [(106.88, 113.25), (103.60, 113.25)])
    add_via(board, '/USB_CC1', 103.60, 113.25)
    add_track(board, '/USB_CC1', B, SIG, [(103.60, 113.25), (103.60, 120.70)])
    add_via(board, '/USB_CC1', 103.60, 120.70)
    add_track(board, '/USB_CC1', F, SIG, [(103.60, 120.70), (103.60, 121.49)])

    # --- /USB_CC2 (J1.B5=106.88,116.25 -> R2.1=105.60,121.49) ---
    add_track(board, '/USB_CC2', F, SIG, [(106.88, 116.25), (104.15, 116.25), (104.15, 119.60), (105.60, 120.60), (105.60, 121.49)])

    # --- /USB_VBUS (J1 A4/B9=112.10, J1 A9/B4=116.90, C4.1=103.725,104.50, C1.1=114.225,123.20, U1.1, U1.3) ---
    # Top J1 VBUS -> C4.1 via F.Cu
    add_track(board, '/USB_VBUS', F, 0.30, [(106.88, 112.10), (108.23, 112.10)])
    add_track(board, '/USB_VBUS', F, PWR, [(108.23, 112.10), (108.23, 103.20), (103.725, 103.20), (103.725, 104.50)])
    # Bridge C4.1 around left of J1 on F.Cu (x=100.75 clears Edge.Cuts 100.0 by 0.55mm and S1 101.225 by 0.275mm)
    add_track(board, '/USB_VBUS', F, 0.35, [(103.725, 104.50), (100.75, 104.50), (100.75, 124.20), (108.23, 124.20), (108.23, 123.20)])
    # Bottom J1 VBUS -> C1.1 -> U1.1 -> U1.3
    add_track(board, '/USB_VBUS', F, 0.30, [(106.88, 116.90), (108.23, 116.90)])
    add_track(board, '/USB_VBUS', F, PWR, [(108.23, 116.90), (108.23, 123.20), (109.10, 123.20), (110.20, 124.20), (114.225, 124.20), (114.225, 123.20)])
    add_track(board, '/USB_VBUS', F, PWR, [(114.225, 123.20), (114.225, 125.00), (115.58, 126.35), (118.362, 126.35)])
    add_track(board, '/USB_VBUS', F, 0.30, [(118.362, 126.35), (116.70, 126.35), (116.70, 128.25), (118.362, 128.25)])

    # --- /+3V3 (U1.5=120.638,126.35, C2.1=122.225,123.20, C3.1=130.725,123.20, J2.2=132.00,109.50, U2.1=109.75,108.60, R3.1=106.50,106.99) ---
    add_track(board, '/+3V3', F, PWR, [(120.638, 126.35), (122.225, 126.35), (122.225, 123.20)])
    # C2.1 -> C3.1 -> J2.2 (avoiding C2.2 at 123.775 and C3.2 at 132.275)
    add_track(board, '/+3V3', F, PWR, [(122.225, 123.20), (122.225, 124.30), (129.60, 124.30), (130.725, 123.20)])
    add_track(board, '/+3V3', F, PWR, [(130.725, 123.20), (130.725, 121.90)])
    add_via(board, '/+3V3', 130.725, 121.90)
    add_track(board, '/+3V3', B, PWR, [(130.725, 121.90), (134.80, 121.90), (134.80, 109.50), (132.00, 109.50)])
    # C2.1 -> U2.1 on F.Cu under U2 (x=114.00)
    add_track(board, '/+3V3', F, PWR, [(122.225, 123.20), (122.225, 119.50), (114.00, 119.50), (114.00, 108.60), (109.75, 108.60)])
    # U2.1 -> R3.1 via short B.Cu bridge under VBUS (staying south of antenna keepout y>=107.8 while x>=108.3)
    add_track(board, '/+3V3', F, SIG, [(109.75, 108.60), (111.00, 108.60)])
    add_via(board, '/+3V3', 111.00, 108.60)
    add_track(board, '/+3V3', B, SIG, [(111.00, 108.60), (108.30, 108.60), (106.70, 106.99), (105.50, 106.99)])
    add_via(board, '/+3V3', 105.50, 106.99)
    add_track(board, '/+3V3', F, SIG, [(105.50, 106.99), (106.50, 106.99)])

    # --- /EN (U2.2=109.75,110.10, R3.2=106.50,108.01, SW1.1=102.625,127.30) ---
    add_track(board, '/EN', F, SIG, [(109.75, 110.10), (111.20, 110.10)])
    add_via(board, '/EN', 111.20, 110.10)
    # To R3.2 on B.Cu
    add_track(board, '/EN', B, SIG, [(111.20, 110.10), (109.00, 110.10), (107.00, 108.20), (105.20, 108.20)])
    add_via(board, '/EN', 105.20, 108.20)
    add_track(board, '/EN', F, SIG, [(105.20, 108.20), (106.50, 108.01)])
    # Hop under PROBE_AO on B.Cu to (111.20, 113.00), then F.Cu down to (111.20, 123.50), then B.Cu to SW1.1
    add_track(board, '/EN', B, SIG, [(111.20, 110.10), (111.20, 113.00)])
    add_via(board, '/EN', 111.20, 113.00)
    add_track(board, '/EN', F, SIG, [(111.20, 113.00), (111.20, 123.50)])
    add_via(board, '/EN', 111.20, 123.50)
    add_track(board, '/EN', B, SIG, [(111.20, 123.50), (111.20, 125.00), (102.625, 125.00), (102.625, 125.80)])
    add_via(board, '/EN', 102.625, 125.80)
    add_track(board, '/EN', F, SIG, [(102.625, 125.80), (102.625, 127.30)])

    # --- /PROBE_AO (U2.3=109.75,111.60 -> J2.3=132.00,107.50) ---
    add_track(board, '/PROBE_AO', F, SIG, [(109.75, 111.60), (112.40, 111.60)])
    add_via(board, '/PROBE_AO', 112.40, 111.60)
    add_track(board, '/PROBE_AO', B, SIG, [(112.40, 111.60), (125.00, 111.60), (129.10, 107.50), (132.00, 107.50)])

    # --- /BOOT_N (U2.18=127.25,108.60 -> SW2.1=128.625,127.30) ---
    # Route down F.Cu at x=128.80, with short B.Cu hops under U2.14/U2.13 and under +3V3
    add_track(board, '/BOOT_N', F, SIG, [(127.25, 108.60), (128.80, 108.60), (128.80, 113.40)])
    add_via(board, '/BOOT_N', 128.80, 113.40)
    add_track(board, '/BOOT_N', B, SIG, [(128.80, 113.40), (128.80, 117.30)])
    add_via(board, '/BOOT_N', 128.80, 117.30)
    add_track(board, '/BOOT_N', F, SIG, [(128.80, 117.30), (128.80, 123.30)])
    add_via(board, '/BOOT_N', 128.80, 123.30)
    add_track(board, '/BOOT_N', B, SIG, [(128.80, 123.30), (128.80, 125.60)])
    add_via(board, '/BOOT_N', 128.80, 125.60)
    add_track(board, '/BOOT_N', F, SIG, [(128.80, 125.60), (128.80, 127.30), (128.625, 127.30)])

    # --- /GND ties & stitching vias ---
    # J1 SMD GND pads A1/B12 (106.88, 111.30) and A12/B1 (106.88, 117.70) to S1 PTH pads
    add_track(board, '/GND', F, 0.35, [(106.88, 111.30), (106.305, 110.18)])
    add_track(board, '/GND', F, 0.35, [(106.88, 117.70), (106.305, 118.82)])

    # U2 thermal pad 19 (3x3 grid at x=[118.36, 119.41, 120.56], y=[113.70, 114.80, 115.90])
    # Connect rows & cols with zero dangling stubs, vias at outer corners
    add_track(board, '/GND', F, 0.50, [(117.20, 113.70), (121.60, 113.70)])
    add_track(board, '/GND', F, 0.50, [(118.36, 114.80), (120.56, 114.80)])
    add_track(board, '/GND', F, 0.50, [(117.20, 115.90), (121.60, 115.90)])
    add_track(board, '/GND', F, 0.50, [(117.20, 113.70), (117.20, 115.90)])
    add_track(board, '/GND', F, 0.50, [(118.36, 113.70), (118.36, 115.90)])
    add_track(board, '/GND', F, 0.50, [(119.41, 113.70), (119.41, 115.90)])
    add_track(board, '/GND', F, 0.50, [(120.56, 113.70), (120.56, 115.90)])
    add_track(board, '/GND', F, 0.50, [(121.60, 113.70), (121.60, 115.90)])
    for vx, vy in [(117.20, 113.70), (117.20, 115.90), (121.60, 113.70), (121.60, 115.90)]:
        add_via(board, '/GND', vx, vy)

    # GND vias for F.Cu GND pads -> B.Cu GND plane
    gnd_ties = [
        ((109.75, 120.60), (109.75, 122.20)),  # U2.9
        ((118.362, 127.30), (119.50, 127.30)), # U1.2 (via under SOT23 body)
        ((110.375, 127.30), (110.375, 125.70)),# SW1.2
        ((136.375, 127.30), (136.375, 125.70)),# SW2.2
        ((103.60, 122.51), (103.60, 123.50)),  # R1.2
        ((105.60, 122.51), (105.60, 123.50)),  # R2.2
        ((115.775, 123.20), (117.00, 123.20)), # C1.2
        ((123.775, 123.20), (125.00, 123.20)), # C2.2
        ((132.275, 123.20), (133.50, 123.20)), # C3.2
    ]
    for (px, py), (vx, vy) in gnd_ties:
        add_track(board, '/GND', F, 0.35, [(px, py), (vx, vy)])
        add_via(board, '/GND', vx, vy)

    # C4.2 (105.275, 104.50) sits above y=107.5 (B.Cu GND zone top edge), route down into B.Cu zone
    add_track(board, '/GND', F, 0.35, [(105.275, 104.50), (105.275, 105.50), (103.50, 105.50), (103.50, 108.50)])
    add_via(board, '/GND', 103.50, 108.50)

    # 5. Fill all zones
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())

    pcbnew.SaveBoard(str(PCB_PATH), board)
    print('Saved and filled:', PCB_PATH)


if __name__ == '__main__':
    main()
