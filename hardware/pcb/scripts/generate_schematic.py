#!/usr/bin/env python3
"""Generate the TreeMinder compact schematic and project support files."""
from __future__ import annotations
import os, re, uuid, pathlib, textwrap

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = pathlib.Path(__file__).resolve().parents[3]
KICAD = pathlib.Path(os.environ.get('KICAD9_SHARE_DIR', '/usr/share/kicad'))
OUT = ROOT / 'treeminder.kicad_sch'

def U():
    return str(uuid.uuid4())

def extract_top_block(text: str, name: str) -> str:
    marker = f'(symbol "{name}"'
    start = text.find(marker)
    if start < 0:
        raise KeyError(f'symbol {name} not found')
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == '\\':
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[start:i+1]
    raise ValueError(f'unbalanced symbol {name}')

LIB_FILES = {
    'RF_Module': KICAD / 'symbols/RF_Module.kicad_sym',
    'Device': KICAD / 'symbols/Device.kicad_sym',
    'Connector': KICAD / 'symbols/Connector.kicad_sym',
    'Connector_Generic': KICAD / 'symbols/Connector_Generic.kicad_sym',
    'Switch': KICAD / 'symbols/Switch.kicad_sym',
    'Regulator_Linear': KICAD / 'symbols/Regulator_Linear.kicad_sym',
    'Power_Protection': KICAD / 'symbols/Power_Protection.kicad_sym',
    'power': KICAD / 'symbols/power.kicad_sym',
}

# Components: ref, lib_id, value, footprint, x, y, orientation, net map by pin number or name
# Pin maps may use numeric keys; USB pins use names.
COMPONENTS = [
    dict(ref='U2', lib='RF_Module', name='ESP32-C3-WROOM-02', value='ESP32-C3-WROOM-02-N4',
         fp='Espressif:ESP32-C3-WROOM-02', x=250.0, y=100.0, rot=0,
         nets={'1':'+3V3','2':'EN','3':'PROBE_AO','9':'GND','13':'USB_D-_MCU','14':'USB_D+_MCU','18':'BOOT_N','19':'GND'}),
    dict(ref='J1', lib='Connector', name='USB_C_Receptacle', value='USB-C',
         fp='Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal', x=60.0, y=80.0, rot=0,
         nets={'S1':'GND','A1':'GND','A12':'GND','B1':'GND','B12':'GND',
               'A4':'USB_VBUS','A9':'USB_VBUS','B4':'USB_VBUS','B9':'USB_VBUS',
               'A5':'USB_CC1','B5':'USB_CC2','A7':'USB_D-','B7':'USB_D-','A6':'USB_D+','B6':'USB_D+'}),
    dict(ref='U1', lib='Regulator_Linear', name='AP2204K-1.5', value='AP2112K-3.3',
         fp='Package_TO_SOT_SMD:SOT-23-5', x=80.0, y=180.0, rot=0,
         nets={'1':'USB_VBUS','2':'GND','3':'USB_VBUS','5':'+3V3'}, nc={'4'}),
    dict(ref='J2', lib='Connector_Generic', name='Conn_01x03', value='PROBE_2.54',
         fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', x=350.0, y=100.0, rot=0,
         nets={'1':'GND','2':'+3V3','3':'PROBE_AO'}),
    dict(ref='R1', lib='Device', name='R', value='5.1k', fp='Resistor_SMD:R_0402_1005Metric', x=60.0, y=130.0, rot=0, nets={'1':'USB_CC1','2':'GND'}),
    dict(ref='R2', lib='Device', name='R', value='5.1k', fp='Resistor_SMD:R_0402_1005Metric', x=60.0, y=145.0, rot=0, nets={'1':'USB_CC2','2':'GND'}),
    dict(ref='R3', lib='Device', name='R', value='10k', fp='Resistor_SMD:R_0402_1005Metric', x=200.0, y=60.0, rot=0, nets={'1':'+3V3','2':'EN'}),
    dict(ref='R4', lib='Device', name='R', value='0R', fp='Resistor_SMD:R_0402_1005Metric', x=180.0, y=130.0, rot=0, nets={'1':'USB_D-_MCU','2':'USB_D-'}),
    dict(ref='R5', lib='Device', name='R', value='0R', fp='Resistor_SMD:R_0402_1005Metric', x=180.0, y=145.0, rot=0, nets={'1':'USB_D+_MCU','2':'USB_D+'}),
    dict(ref='C1', lib='Device', name='C', value='10uF', fp='Capacitor_SMD:C_0603_1608Metric', x=105.0, y=180.0, rot=0, nets={'1':'USB_VBUS','2':'GND'}),
    dict(ref='C2', lib='Device', name='C', value='10uF', fp='Capacitor_SMD:C_0603_1608Metric', x=125.0, y=180.0, rot=0, nets={'1':'+3V3','2':'GND'}),
    dict(ref='C3', lib='Device', name='C', value='0.1uF', fp='Capacitor_SMD:C_0603_1608Metric', x=270.0, y=170.0, rot=0, nets={'1':'+3V3','2':'GND'}),
    dict(ref='C4', lib='Device', name='C', value='0.1uF', fp='Capacitor_SMD:C_0603_1608Metric', x=60.0, y=200.0, rot=0, nets={'1':'USB_VBUS','2':'GND'}),
    dict(ref='SW1', lib='Switch', name='SW_Push', value='RESET', fp='Button_Switch_SMD:SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS', x=200.0, y=40.0, rot=0, nets={'1':'EN','2':'GND'}),
    dict(ref='SW2', lib='Switch', name='SW_Push', value='BOOT', fp='Button_Switch_SMD:SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS', x=230.0, y=40.0, rot=0, nets={'1':'BOOT_N','2':'GND'}),
    dict(ref='C5', lib='Device', name='C', value='1uF', fp='Capacitor_SMD:C_0402_1005Metric', x=215.0, y=65.0, rot=0, nets={'1':'EN','2':'GND'}),
    dict(ref='U3', lib='Power_Protection', name='USBLC6-4SC6', value='USBLC6-4SC6', fp='Package_TO_SOT_SMD:SOT-23-6', x=90.0, y=100.0, rot=0,
         nets={'1':'USB_D-','2':'GND','3':'USB_D+','5':'USB_VBUS'}),
]

GRID = 1.27
def snap(v):
    return round(v / GRID) * GRID

PIN_AT_RE = re.compile(r'\(at\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\)')
PIN_NUM_RE = re.compile(r'\(number\s+"([^"]+)"')
NAME_RE = re.compile(r'\(name\s+"([^"]*)"')

def balanced_block(text: str, start: int) -> str:
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == '\\':
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[start:i+1]
    raise ValueError('unbalanced pin block')

def get_symbol_text(lib_id: str) -> str:
    lib, name = lib_id.split(':')
    text = LIB_FILES[lib].read_text()
    return extract_top_block(text, name)

def pins_from_symbol(sym: str):
    out = []
    pos = 0
    while True:
        idx = sym.find('(pin ', pos)
        if idx < 0:
            break
        block = balanced_block(sym, idx)
        pos = idx + len(block)
        at = PIN_AT_RE.search(block)
        num = PIN_NUM_RE.search(block)
        nm = NAME_RE.search(block)
        if at and num:
            out.append(dict(num=num.group(1), name=nm.group(1) if nm else '',
                            x=float(at.group(1)), y=float(at.group(2)), ang=float(at.group(3))))
    # Symbols that extend another symbol inherit its pins. Search all loaded libs.
    if not out:
        ext = re.search(r'\(extends\s+"([^"]+)"', sym)
        if ext:
            parent = ext.group(1)
            if ':' in parent:
                return pins_from_symbol(get_symbol_text(parent))
            for lib, path in LIB_FILES.items():
                text = path.read_text()
                marker = f'(symbol "{parent}"'
                if marker in text:
                    start = text.find(marker)
                    depth = 0; in_str = False; esc = False
                    for i in range(start, len(text)):
                        c = text[i]
                        if in_str:
                            if esc: esc = False
                            elif c == '\\': esc = True
                            elif c == '"': in_str = False
                            continue
                        if c == '"': in_str = True
                        elif c == '(': depth += 1
                        elif c == ')':
                            depth -= 1
                            if depth == 0:
                                return pins_from_symbol(text[start:i+1])
            raise KeyError(f'parent symbol {parent} not found')
    return out

def transform(x, y, rot):
    # Symbol library Y is up; schematic Y is down.
    xs, ys = x, -y
    if rot == 0: return xs, ys
    if rot == 90: return ys, -xs
    if rot == 180: return -xs, -ys
    if rot == 270: return -ys, xs
    raise ValueError(rot)

# lib_symbols definitions
lib_ids = []
for c in COMPONENTS:
    libid = f"{c['lib']}:{c['name']}"
    if libid not in lib_ids: lib_ids.append(libid)
for libid in ['power:PWR_FLAG']:
    if libid not in lib_ids: lib_ids.append(libid)
lib_defs = []
for libid in lib_ids:
    txt = get_symbol_text(libid)
    # Rewrite top-level symbol name and any extends to full lib ids.
    lib, name = libid.split(':')
    if name in set():
        pass  # keep parent symbols under their local names for `extends`
    else:
        txt = txt.replace(f'(symbol "{name}"', f'(symbol "{libid}"', 1)
    lib_defs.append(txt)

lines = []
lines.append('(kicad_sch (version 20230121) (generator eeschema)')
ROOT_UUID = U()
lines.append(f'  (uuid {ROOT_UUID})')
lines.append('  (paper "A3")')
lines.append('  (lib_symbols')
for d in lib_defs: lines.append(textwrap.indent(d.rstrip(), '    '))
lines.append('  )')

# Short wire stubs plus labels at their free ends.
def add_label(net, px, py, cx=None, cy=None):
    # Always stub horizontally; adjacent pins are separated vertically.
    dx = px - cx if cx is not None else 0
    lx, ly = px + (2.54 if dx >= 0 else -2.54), py
    lines.append(f'  (wire (pts (xy {px:.4f} {py:.4f}) (xy {lx:.4f} {ly:.4f}))')
    lines.append('    (stroke (width 0) (type default))')
    lines.append(f'    (uuid {U()})')
    lines.append('  )')
    lines.append(f'  (label "{net}" (at {lx:.4f} {ly:.4f} 0) (fields_autoplaced)')
    lines.append(f'    (uuid {U()})')
    lines.append('    (effects (font (size 1.27 1.27)) (justify left bottom))')
    lines.append('  )')

def add_no_connect(x, y):
    lines.append(f'  (no_connect (at {x:.4f} {y:.4f}) (uuid {U()}))')

for c in COMPONENTS:
    libid = f"{c['lib']}:{c['name']}"
    sym = get_symbol_text(libid)
    pmap = c.get('nets', {})
    ncmap = set(c.get('nc', set()))
    for p in pins_from_symbol(sym):
        net = pmap.get(p['num'])
        if c.get('nets_by_name') and p['name'] in c['nets_by_name']:
            net = c['nets_by_name'][p['name']]
        dx, dy = transform(p['x'], p['y'], c['rot'])
        px, py = snap(c['x']) + dx, snap(c['y']) + dy
        if net:
            add_label(net, px, py, c['x'], c['y'])
        else:
            add_no_connect(px, py)

# PWR_FLAGs to declare power nets driven
for idx, (net, x, y) in enumerate([('GND', 60.0, 250.0), ('USB_VBUS', 140.0, 250.0)], 1):
    x, y = snap(x), snap(y)
    flagref = f'#FLG{idx:02d}'
    lines.append(f'  (symbol (lib_id "power:PWR_FLAG") (at {x} {y} 0) (unit 1)')
    lines.append('    (in_bom no) (on_board yes) (dnp no)')
    lines.append(f'    (uuid {U()})')
    lines.append(f'    (property "Reference" "{flagref}" (at {x} {y+2.54} 0) (effects (font (size 1.27 1.27)) hide))')
    lines.append(f'    (property "Value" "PWR_FLAG" (at {x} {y+1.27} 0) (effects (font (size 1.27 1.27))))')
    lines.append(f'    (property "Footprint" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))')
    lines.append(f'    (property "Datasheet" "~" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))')
    lines.append(f'    (pin "1" (uuid {U()}))')
    lines.append('    (instances')
    lines.append('      (project "treeminder"')
    lines.append(f'        (path "/{ROOT_UUID}" (reference "{flagref}") (unit 1))')
    lines.append('      )')
    lines.append('    )')
    lines.append('  )')
    add_label(net, x, y, x, y)

# Symbol instances
for c in COMPONENTS:
    libid = f"{c['lib']}:{c['name']}"
    x, y, rot = snap(c['x']), snap(c['y']), c['rot']
    lines.append(f'  (symbol (lib_id "{libid}") (at {x} {y} {rot}) (unit 1)')
    lines.append('    (in_bom yes) (on_board yes) (dnp no)')
    lines.append(f'    (uuid {U()})')
    lines.append(f'    (property "Reference" "{c["ref"]}" (at {x+2.54} {y-2.54} 0) (effects (font (size 1.27 1.27)) (justify left)))')
    lines.append(f'    (property "Value" "{c["value"]}" (at {x+2.54} {y} 0) (effects (font (size 1.27 1.27)) (justify left)))')
    lines.append(f'    (property "Footprint" "{c["fp"]}" (at {x+2.54} {y+2.54} 0) (effects (font (size 1.27 1.27)) hide))')
    lines.append(f'    (property "Datasheet" "~" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))')
    sym = get_symbol_text(libid)
    for p in pins_from_symbol(sym):
        lines.append(f'    (pin "{p["num"]}" (uuid {U()}))')
    lines.append('    (instances')
    lines.append('      (project "treeminder"')
    lines.append(f'        (path "/{ROOT_UUID}" (reference "{c["ref"]}") (unit 1))')
    lines.append('      )')
    lines.append('    )')
    lines.append('  )')

lines.append(')')
OUT.write_text('\n'.join(lines) + '\n')

# Project support files
(ROOT/'treeminder.kicad_pro').write_text(textwrap.dedent('''\
{
  "board": {"design_settings": {}},
  "meta": {"filename": "treeminder.kicad_pro", "version": 1},
  "sheets": [],
  "text_variables": {}
}
'''))
sym_libs = [
    ('RF_Module', 'RF_Module.kicad_sym'),
    ('Connector', 'Connector.kicad_sym'),
    ('Connector_Generic', 'Connector_Generic.kicad_sym'),
    ('Device', 'Device.kicad_sym'),
    ('Switch', 'Switch.kicad_sym'),
    ('Regulator_Linear', 'Regulator_Linear.kicad_sym'),
    ('Power_Protection', 'Power_Protection.kicad_sym'),
    ('power', 'power.kicad_sym'),
]
(ROOT/'sym-lib-table').write_text('(sym_lib_table\n' + '\n'.join(
    f'  (lib (name "{n}")(type "KiCad")(uri "${{KICAD9_SYMBOL_DIR}}/{f}")(options "")(descr ""))'
    for n, f in sym_libs) + '\n)\n')

fp_libs = [
    ('Espressif', '${KIPRJMOD}/Espressif.pretty'),
    ('Connector_USB', '${KICAD9_FOOTPRINT_DIR}/Connector_USB.pretty'),
    ('Connector_JST', '${KICAD9_FOOTPRINT_DIR}/Connector_JST.pretty'),
    ('Connector_PinHeader_2.54mm', '${KICAD9_FOOTPRINT_DIR}/Connector_PinHeader_2.54mm.pretty'),
    ('Package_TO_SOT_SMD', '${KICAD9_FOOTPRINT_DIR}/Package_TO_SOT_SMD.pretty'),
    ('Resistor_SMD', '${KICAD9_FOOTPRINT_DIR}/Resistor_SMD.pretty'),
    ('Capacitor_SMD', '${KICAD9_FOOTPRINT_DIR}/Capacitor_SMD.pretty'),
    ('Button_Switch_SMD', '${KICAD9_FOOTPRINT_DIR}/Button_Switch_SMD.pretty'),
]
(ROOT/'fp-lib-table').write_text('(fp_lib_table\n' + '\n'.join(
    f'  (lib (name "{n}")(type "KiCad")(uri "{u}")(options "")(descr ""))'
    for n, u in fp_libs) + '\n)\n')

print('wrote', OUT)
