#!/usr/bin/env python3
"""Build the TreeMinder compact KiCad PCB from the exported netlist."""
from __future__ import annotations
import os, re, pathlib, importlib.util, argparse
import pcbnew

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = pathlib.Path(__file__).resolve().parents[3]
KICAD = pathlib.Path(os.environ.get('KICAD9_SHARE_DIR', '/usr/share/kicad'))

# Reuse the frozen schematic component table.
spec = importlib.util.spec_from_file_location('g', ROOT/'generate_schematic.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

MM = pcbnew.FromMM
def pt(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))

def parse_netlist(path):
    text = path.read_text()
    def blocks(prefix):
        out=[]; pos=0
        while True:
            idx=text.find(prefix,pos)
            if idx<0: break
            depth=0; instr=False; esc=False
            for i in range(idx,len(text)):
                c=text[i]
                if instr:
                    if esc: esc=False
                    elif c=='\\': esc=True
                    elif c=='"': instr=False
                    continue
                if c=='"': instr=True
                elif c=='(': depth+=1
                elif c==')':
                    depth-=1
                    if depth==0:
                        out.append(text[idx:i+1]); pos=i+1; break
            else:
                break
        return out
    comps = {}
    for block in blocks('(comp '):
        refm = re.search(r'\(ref "([^"]+)"', block)
        if not refm: continue
        ref = refm.group(1)
        fp = re.search(r'\(footprint "([^"]+)"', block)
        comps[ref] = fp.group(1) if fp else ''
    nets = {}
    for block in blocks('(net '):
        nm = re.search(r'\(name "([^"]+)"', block)
        if not nm: continue
        name = nm.group(1)
        nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', block)
        nets[name] = nodes
    return comps, nets

PLACEMENTS = {
    'U2': (118.5, 114.5, 0),
    'J1': (104.2, 114.5, 90),
    'J2': (130.5, 114.5, 90),
    'U1': (119.5, 127.5, 0),
    'SW1': (106.5, 127.5, 0),
    'SW2': (132.5, 127.5, 0),
    'R1': (104.0, 121.0, 90),
    'R2': (108.0, 121.0, 90),
    'R3': (105.0, 104.0, 90),
    'R4': (105.0, 106.5, 90),
    'R5': (105.0, 109.0, 90),
    'C1': (116.0, 122.5, 0),
    'C2': (123.0, 122.5, 0),
    'C3': (131.0, 122.5, 0),
    'C4': (105.0, 101.5, 0),
    'C5': (108.0, 109.2, 0),
    'U3': (113.5, 119.0, 0),
}

LIBDIRS = {
    'Espressif': REPO/'hardware/pcb/Espressif.pretty',
    'Connector_USB': KICAD/'footprints/Connector_USB.pretty',
    'Connector_JST': KICAD/'footprints/Connector_JST.pretty',
    'Connector_PinHeader_2.54mm': KICAD/'footprints/Connector_PinHeader_2.54mm.pretty',
    'Package_TO_SOT_SMD': KICAD/'footprints/Package_TO_SOT_SMD.pretty',
    'Resistor_SMD': KICAD/'footprints/Resistor_SMD.pretty',
    'Capacitor_SMD': KICAD/'footprints/Capacitor_SMD.pretty',
    'Button_Switch_SMD': KICAD/'footprints/Button_Switch_SMD.pretty',
}

def add_outline(board, x0=100.0, y0=100.0, x1=139.0, y1=130.0):
    corners = [(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
    for (ax,ay),(bx,by) in zip(corners, corners[1:]):
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(pt(ax,ay)); seg.SetEnd(pt(bx,by))
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetWidth(MM(0.1))
        board.Add(seg)

def add_rule_area(board, x0, y0, x1, y1, name):
    zone = pcbnew.ZONE(board)
    zone.SetIsRuleArea(True)
    zone.SetLayerSet(pcbnew.LSET.AllCuMask())
    zone.SetDoNotAllowCopperPour(True)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowPads(True)
    zone.SetDoNotAllowFootprints(True)
    zone.SetZoneName(name)
    poly = zone.Outline()
    poly.NewOutline()
    for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]:
        poly.Append(MM(x), MM(y))
    board.Add(zone)

def add_ground_zone(board, x0=100.5, y0=107.5, x1=137.5, y1=129.5):
    zone = pcbnew.ZONE(board)
    zone.SetLayer(pcbnew.B_Cu)
    zone.SetNet(board.FindNet('/GND'))
    poly = zone.Outline()
    poly.NewOutline()
    for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]:
        poly.Append(MM(x), MM(y))
    board.Add(zone)
    return zone

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(ROOT/'treeminder.kicad_pcb'))
    ap.add_argument('--print-pads', action='store_true')
    args = ap.parse_args()

    comps, nets = parse_netlist(ROOT/'treeminder.net')
    board = pcbnew.BOARD()
    # Two-layer board.
    board.SetCopperLayerCount(2)

    # Nets from netlist.
    netmap = {}
    for name in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        netmap[name] = n

    fps = {}
    for ref, fp_id in comps.items():
        lib, name = fp_id.split(':')
        fp = pcbnew.FootprintLoad(str(LIBDIRS[lib]), name)
        if fp is None:
            raise SystemExit(f'footprint missing: {fp_id}')
        x,y,rot = PLACEMENTS[ref]
        fp.SetReference(ref)
        # preserve schematic value
        comp_def = next(c for c in g.COMPONENTS if c['ref']==ref)
        fp.SetValue(comp_def['value'])
        fp.SetPosition(pt(x,y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        fps[ref] = fp

    # Assign nets by pin number from netlist.
    for netname, nodes in nets.items():
        net = netmap[netname]
        for ref, pin in nodes:
            fp = fps.get(ref)
            if not fp: continue
            for pad in fp.Pads():
                if pad.GetNumber() == pin:
                    pad.SetNet(net)

    add_outline(board)
    # Antenna area: module local x -9..+9, y -13..-7 => board coords.
    add_rule_area(board, 108.5, 101.0, 128.5, 107.5, 'ESP32-C3 antenna keepout')
    add_ground_zone(board, 100.5, 107.5, 138.5, 129.5)

    pcbnew.SaveBoard(args.out, board)
    print('saved', args.out)

    if args.print_pads:
        for ref in ['J1','U2','J2','U1','SW1','SW2','R1','R2','R3','R4','R5','C1','C2','C3','C4','C5','U3']:
            fp=fps[ref]
            print(f'== {ref} {fp.GetPosition().x/1e6:.2f},{fp.GetPosition().y/1e6:.2f}')
            for pad in fp.Pads():
                p=pad.GetPosition()
                print(f'  {pad.GetNumber():>4} {pad.GetNetname():<16} {p.x/1e6:7.2f} {p.y/1e6:7.2f}')

if __name__ == '__main__':
    main()
