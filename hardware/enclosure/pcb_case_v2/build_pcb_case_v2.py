"""Build v2 slim, stepped, clean-line 2-piece M3 heat-set-insert enclosure for the
TreeMinder 39 x 30 mm carrier PCB (treeminder.kicad_pcb @ 9ae103ef) + Soil Moisture Sensor v2.0.

Key improvements over v1:
- Width slashed from 46.0 mm -> 35.0 mm (matches drop-leg; eliminates side bulges/flares).
- Front electronics deck stepped down at 45 deg from 35.4 mm (probe/J2 turret) to 22.4 mm
  (only 14.6 mm above the tree-stand rim!).
- Flush USB-C mouth via sculpted 45-deg front pocket so molded plugs click in cleanly.
- Both BottomLBody and TopLid print upright flat on their bottoms (TopLid uses 45-deg roof
  transition & inner chamfers + 2x 1.75 mm filament alignment pin sockets).
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

OUT_DIR = r"z:\3dscan\treeminder_pcb_case"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Parametric Dimensions [mm]
# ---------------------------------------------------------------------------
WALL = 1.68            # 4 x 0.42 mm nozzle line width
FLOOR_WING = 1.60      # Solid floor under flat B.Cu PCB (Z_STEP=7.80 -> Z_PCB_BOT=9.40)

# Outer Envelope (Slim 35.0 mm width!)
X_BACK = 0.0
X_LEG = 13.50          # Inside basin rim stop
X_CRADLE0 = 22.00      # 8.50 mm wide rim saddle (13.5..22.0)
X_CRADLE1 = 25.50      # 3.50 mm thick cradle lip
Z_CRADLE_BOT = 1.30    # 6.50 mm downward hook below Z_STEP=7.80
X_FRONT = 58.00        # Nose length housing front M3 bosses beside sculpted USB-C bay

Y_HALF = 17.50         # 35.00 mm uniform sleek body width
Y_LEG_BOT_HALF = 14.25 # 28.50 mm slim bottom drop-leg width (45 deg taper below Z_STEP)

Z_BOT = 0.00           # Water fill line
Z_STEP = 7.80          # Rim saddle underside
Z_SPLIT = 17.40        # Flat horizontal split above USB-C cutout
Z_TOP_FRONT = 23.40    # Low-profile front deck (only 15.6 mm above rim; flushes M3 socket heads!)
Z_TOP_REAR = 35.40     # Compact turret over 32.5 mm probe JST + 27.5 mm J2 DuPont
X_SLOPE0 = 20.50       # Rear turret front edge
X_SLOPE1 = X_SLOPE0 + (Z_TOP_REAR - Z_TOP_FRONT)  # 32.50 (exact 45 deg top slope!)

FILLET_R = 2.40
CHAMFER_EDGE = 0.45

# 39 x 30 x 1.6 mm Carrier PCB datums (treeminder.kicad_pcb @ 9ae103ef)
PCB_X0 = 11.50
PCB_X1 = 50.50
PCB_HALF_Y = 15.00
PCB_Z0 = Z_STEP + FLOOR_WING  # 9.40
PCB_Z1 = PCB_Z0 + 1.60        # 11.00
PCB_CLEAR_XY = 0.40

# J1 USB-C (mouth at X=50.97, Y=+0.30, Z=11.00..14.16)
USB_Y_CENTER = 0.30
USB_Z_CENTER = 12.58
USB_W = 12.80
USB_H = 6.40
USB_CORNER_R = 1.40
USB_WALL_X = 52.65     # 1.68 mm past 50.97 mouth; front nose bevels open 45 deg to X_FRONT=58.00

# Vertical Soil Moisture Sensor v2.0 (X = 7.50 .. 9.10 mm, Y = -11.4 .. +11.4 top / +/-10.0 blade)
SENS_X0 = 7.50
SENS_X1 = 9.10
SLOT_W = 21.60
SLOT_X_MARGIN = 0.45
BLOCKER_Z0 = 9.00
BLOCKER_Z1 = 25.00
BLOCKER_X1 = 5.80

# M3 Heat-Set Insert Bosses (tucked completely inside 35.0 mm width!)
# Rear corners: X=3.70, Y=+/-13.10 (X_max=7.25 clears Sens_X0=7.50 & +/-4.5 JST; above Z_STEP where width is +/-17.50)
# Front corners: X=54.30, Y=+/-13.20 (flanks sculpted USB-C bay; clears 51.05 PCB bay & 58.0 front nose)
M3_BOSSES = (
    (3.70, -13.10),
    (3.70,  13.10),
    (54.30, -13.20),
    (54.30,  13.20),
)
M3_INSERT_BORE_D = 4.30
M3_INSERT_DEPTH = 6.00
M3_BOSS_R = 3.55         # 7.10 mm OD (rear bosses clear X=7.50 sensor & stay inside +/-17.50 wall)
M3_SHANK_D = 3.40
M3_HEAD_D = 6.00
M3_FLANGE_Z = 20.20      # 2.80 mm clamping flange + 3.20 mm flush M3 socket-head recess -> M3 x 8 mm screws!

# 4x M3 screws handle alignment cleanly with solid 2.10 mm side walls (no side-wall holes)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0


def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def rounded_rect_2d(x0, x1, y0, y1, r, segs=6):
    r = min(r, (x1 - x0) * 0.45, (y1 - y0) * 0.45)
    if r <= 1e-5:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    pts = []
    corners = [
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
        (x1 - r, y0 + r, 1.5 * math.pi, 2.0 * math.pi),
        (x1 - r, y1 - r, 0.0, 0.5 * math.pi),
        (x0 + r, y1 - r, 0.5 * math.pi, math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(segs + 1):
            a = a0 + (a1 - a0) * (i / segs)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def make_lofted_z_prism(name, level_specs):
    bm = bmesh.new()
    rings = [[bm.verts.new((px, py, z)) for px, py in pts] for z, pts in level_specs]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n):
            jn = (j + 1) % n
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def make_extruded_xz_prism(name, prof_xz, y0, y1):
    """Build a watertight manifold solid by extruding an (x, z) profile along Y=[y0, y1]."""
    bm = bmesh.new()
    v0 = [bm.verts.new((px, y0, pz)) for px, pz in prof_xz]
    v1 = [bm.verts.new((px, y1, pz)) for px, pz in prof_xz]
    n = len(prof_xz)
    for i in range(n):
        inext = (i + 1) % n
        bm.faces.new((v0[i], v0[inext], v1[inext], v1[i]))
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def make_box(name, x0, x1, y0, y1, z0, z1):
    return make_lofted_z_prism(name, [
        (z0, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]),
        (z1, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]),
    ])


def make_stepped_bore_z(name, cx, cy, levels_zr, segs=36):
    specs = []
    for z, r in levels_zr:
        pts = [(cx + r * math.cos(2 * math.pi * i / segs), cy + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
        specs.append((z, pts))
    return make_lofted_z_prism(name, specs)


def apply_boolean(target, cutter, op='DIFFERENCE'):
    mod = target.modifiers.new(name=f"Bool_{cutter.name}", type='BOOLEAN')
    mod.operation = op
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def make_usbc_cutters():
    """Return (through_slot_cutter, 45deg_nose_bevel_cutter) for flush USB-C plug access."""
    bm = bmesh.new()
    ur = USB_CORNER_R
    uy0, uy1 = USB_Y_CENTER - USB_W * 0.5, USB_Y_CENTER + USB_W * 0.5
    uz0, uz1 = USB_Z_CENTER - USB_H * 0.5, USB_Z_CENTER + USB_H * 0.5
    corners = [
        (uy0 + ur, uz0 + ur, math.pi, 1.5 * math.pi),
        (uy1 - ur, uz0 + ur, 1.5 * math.pi, 2.0 * math.pi),
        (uy1 - ur, uz1 - ur, 0.0, 0.5 * math.pi),
        (uy0 + ur, uz1 - ur, 0.5 * math.pi, math.pi),
    ]
    pts = []
    for cy, cz, a0, a1 in corners:
        for i in range(6):
            a = a0 + (a1 - a0) * (i / 5)
            pts.append((cy + ur * math.cos(a), cz + ur * math.sin(a)))
    v0 = [bm.verts.new((PCB_X1 - 1.5, py, pz)) for py, pz in pts]
    v1 = [bm.verts.new((X_FRONT + 2.0, py, pz)) for py, pz in pts]
    n = len(pts)
    for i in range(n):
        inext = (i + 1) % n
        bm.faces.new((v0[i], v0[inext], v1[inext], v1[i]))
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("USBC_Slot")
    bm.to_mesh(mesh)
    bm.free()
    slot_obj = bpy.data.objects.new("USBC_Slot", mesh)
    bpy.context.scene.collection.objects.link(slot_obj)

    # 45-deg sculpted recess from X_FRONT=58.00 back to USB_WALL_X=52.65
    # Keeps center wall 1.68 mm thin so standard USB-C plugs click cleanly without hitting the nose!
    depth = X_FRONT - USB_WALL_X  # 5.35 mm
    bevel_obj = make_lofted_z_prism("USBC_Bevel", [
        (USB_Z_CENTER - 4.10 - depth, rounded_rect_2d(X_FRONT + 1.0, X_FRONT + 3.0, USB_Y_CENTER - 7.3 - depth, USB_Y_CENTER + 7.3 + depth, 1.5)),
        (USB_Z_CENTER - 4.10, rounded_rect_2d(USB_WALL_X, X_FRONT + 3.0, USB_Y_CENTER - 7.3, USB_Y_CENTER + 7.3, 1.5)),
        (USB_Z_CENTER + 4.10, rounded_rect_2d(USB_WALL_X, X_FRONT + 3.0, USB_Y_CENTER - 7.3, USB_Y_CENTER + 7.3, 1.5)),
        (USB_Z_CENTER + 4.10 + depth, rounded_rect_2d(X_FRONT + 1.0, X_FRONT + 3.0, USB_Y_CENTER - 7.3 - depth, USB_Y_CENTER + 7.3 + depth, 1.5)),
    ])
    #Wait: make_lofted_z_prism connects rings vertically; for an X-facing conical pocket, loft along X!
    bpy.data.objects.remove(bevel_obj, do_unlink=True)

    # Loft sculpted pocket along X from USB_WALL_X (smaller YZ rect) to X_FRONT+1 (wider YZ rect)
    bm2 = bmesh.new()
    y_in = 7.30
    z_in_lo = USB_Z_CENTER - 4.00   # 8.58
    z_in_hi = USB_Z_CENTER + 4.00   # 16.58
    # At X = X_FRONT (dx=5.35): flare +/-2.80 in Y (stays inside +/-10.4, well clear of M3 at +/-13.2!) and up/down in Z
    y_out = 9.80
    z_out_lo = Z_STEP - 0.50
    z_out_hi = Z_TOP_FRONT - 2.60   # 19.80 -> keeps top front edge of TopLid crisp & continuous!
    r_in = rounded_rect_2d(USB_Y_CENTER - y_in, USB_Y_CENTER + y_in, z_in_lo, z_in_hi, 1.5)
    r_out = rounded_rect_2d(USB_Y_CENTER - y_out, USB_Y_CENTER + y_out, z_out_lo, z_out_hi, 2.0)
    ring_a = [bm2.verts.new((USB_WALL_X, py, pz)) for py, pz in r_in]
    ring_b = [bm2.verts.new((X_FRONT + 1.5, py, pz)) for py, pz in r_out]
    m = len(ring_a)
    for i in range(m):
        inext = (i + 1) % m
        bm2.faces.new((ring_a[i], ring_a[inext], ring_b[inext], ring_b[i]))
    bm2.faces.new(list(reversed(ring_a)))
    bm2.faces.new(ring_b)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    m2 = bpy.data.meshes.new("USBC_BevelPocket")
    bm2.to_mesh(m2)
    bm2.free()
    bevel_obj = bpy.data.objects.new("USBC_BevelPocket", m2)
    bpy.context.scene.collection.objects.link(bevel_obj)
    return slot_obj, bevel_obj


def build_bottom_body(col_asm):
    # 1. Slim Drop-Leg (X=0..13.50, Z=0..Z_STEP+1.5): tapers 45 deg from +/-14.25 at Z=4.55 out to +/-17.50 at Z=7.80
    z_taper_start = Z_STEP - (Y_HALF - Y_LEG_BOT_HALF)  # 7.80 - 3.25 = 4.55
    leg = make_lofted_z_prism("BottomLBody_Assembled", [
        (Z_BOT, rounded_rect_2d(X_BACK + CHAMFER_EDGE, X_LEG - CHAMFER_EDGE, -Y_LEG_BOT_HALF + CHAMFER_EDGE, Y_LEG_BOT_HALF - CHAMFER_EDGE, FILLET_R - CHAMFER_EDGE)),
        (Z_BOT + CHAMFER_EDGE, rounded_rect_2d(X_BACK, X_LEG, -Y_LEG_BOT_HALF, Y_LEG_BOT_HALF, FILLET_R)),
        (z_taper_start, rounded_rect_2d(X_BACK, X_LEG, -Y_LEG_BOT_HALF, Y_LEG_BOT_HALF, FILLET_R)),
        (Z_STEP, rounded_rect_2d(X_BACK, X_LEG, -Y_HALF, Y_HALF, FILLET_R)),
        (Z_STEP + 1.50, rounded_rect_2d(X_BACK, X_LEG, -Y_HALF, Y_HALF, FILLET_R)),
    ])

    # 2. Sleek Straight-Sided Wing Body (X=0..X_FRONT, Y=+/-17.50, Z=Z_STEP..Z_SPLIT)
    wing = make_lofted_z_prism("WingBody", [
        (Z_STEP, rounded_rect_2d(X_BACK, X_FRONT, -Y_HALF, Y_HALF, FILLET_R)),
        (Z_SPLIT, rounded_rect_2d(X_BACK, X_FRONT, -Y_HALF, Y_HALF, FILLET_R)),
    ])
    apply_boolean(leg, wing, 'UNION')

    # 3. Basin Rim Cradle Lip (X=22.0..25.5, Z=1.30..7.80, slim Y=+/-15.50 centered)
    cradle = make_lofted_z_prism("BasinCradleLip", [
        (Z_CRADLE_BOT, rounded_rect_2d(X_CRADLE0 + 0.4, X_CRADLE1 - 0.4, -15.1, 15.1, 0.8)),
        (Z_CRADLE_BOT + 0.4, rounded_rect_2d(X_CRADLE0, X_CRADLE1, -15.5, 15.5, 1.2)),
        (Z_STEP + 0.80, rounded_rect_2d(X_CRADLE0, X_CRADLE1, -15.5, 15.5, 1.2)),
    ])
    apply_boolean(leg, cradle, 'UNION')

    # 4. Upper PCB Cavity (Z=PCB_Z0..Z_SPLIT+2, X=11.10..51.05, Y=+/-15.40)
    cav_upper = make_lofted_z_prism("CavUpper", [
        (PCB_Z0, rounded_rect_2d(PCB_X0 - PCB_CLEAR_XY, PCB_X1 + 0.55, -(PCB_HALF_Y + PCB_CLEAR_XY), PCB_HALF_Y + PCB_CLEAR_XY, 0.9)),
        (Z_SPLIT + 2.0, rounded_rect_2d(PCB_X0 - PCB_CLEAR_XY, PCB_X1 + 0.55, -(PCB_HALF_Y + PCB_CLEAR_XY), PCB_HALF_Y + PCB_CLEAR_XY, 0.9)),
    ])
    apply_boolean(leg, cav_upper, 'DIFFERENCE')

    # 5. Probe Drop-Leg Upper Pocket (Z=9.00..Z_SPLIT+2)
    cav_probe_up = make_box("CavProbeUp", X_BACK + WALL, PCB_X0 + 0.40, -11.90, 11.90, BLOCKER_Z0, Z_SPLIT + 2.0)
    apply_boolean(leg, cav_probe_up, 'DIFFERENCE')

    # 6. Probe Blade Exit Slot (Z=-1.0..9.80, 21.60 x 2.50 mm around X=7.50..9.10)
    slot_cut = make_box("ProbeExitSlot", SENS_X0 - SLOT_X_MARGIN, SENS_X1 + SLOT_X_MARGIN, -SLOT_W * 0.5, SLOT_W * 0.5, -1.0, PCB_Z0 + 0.40)
    apply_boolean(leg, slot_cut, 'DIFFERENCE')

    # 7. JST Blocker (Lower Z=8.8..Z_SPLIT anchored in back wall, Upper Z_SPLIT-0.5..25.0 inset +0.35 from lid back wall)
    blocker_lo = make_box("JSTBlockerBot", X_BACK + WALL - 0.5, BLOCKER_X1, -5.50, 5.50, BLOCKER_Z0 - 0.3, Z_SPLIT)
    apply_boolean(leg, blocker_lo, 'UNION')
    blocker_hi = make_box("JSTBlockerTop", X_BACK + WALL + 0.35, BLOCKER_X1, -5.50, 5.50, Z_SPLIT - 0.5, BLOCKER_Z1)
    apply_boolean(leg, blocker_hi, 'UNION')

    # 8. USB-C slot + sculpted flush bevel pocket
    usbc_slot, usbc_bevel = make_usbc_cutters()
    apply_boolean(leg, usbc_slot, 'DIFFERENCE')
    apply_boolean(leg, usbc_bevel, 'DIFFERENCE')

    # 9. Reinforce rear M3 bosses inside probe bay & drill 4x M3 Heat-Set Insert Bores
    for bx, by in M3_BOSSES:
        if bx < 20.0:
            boss = make_stepped_bore_z(f"BotBoss_{bx}_{by}", bx, by, [
                (Z_STEP + 0.50, M3_BOSS_R),
                (Z_SPLIT, M3_BOSS_R),
            ])
            apply_boolean(leg, boss, 'UNION')
        r_bore = M3_INSERT_BORE_D * 0.5
        z_bot_cone = Z_SPLIT - M3_INSERT_DEPTH - r_bore
        bore = make_stepped_bore_z(f"M3Bore_{bx}_{by}", bx, by, [
            (z_bot_cone, 0.25),
            (Z_SPLIT - M3_INSERT_DEPTH, r_bore),
            (Z_SPLIT - 0.70, r_bore),
            (Z_SPLIT + 0.50, r_bore + 1.20),
        ])
        apply_boolean(leg, bore, 'DIFFERENCE')

    link_to_collection(leg, col_asm)
    return leg


def build_top_lid(col_asm):
    # Sleek Stepped Outer Profile:
    # Rear turret (X=0..20.5) at Z_TOP_REAR=35.40, 45-deg slope down to X=33.50, low front deck at Z_TOP_FRONT=22.40!
    # Plus crisp 2.40 mm vertical corner rounding and 0.45 mm top chamfer!
    prof_xz = [
        (X_BACK, Z_SPLIT),
        (X_FRONT, Z_SPLIT),
        (X_FRONT, Z_TOP_FRONT - CHAMFER_EDGE),
        (X_FRONT - CHAMFER_EDGE, Z_TOP_FRONT),
        (X_SLOPE1, Z_TOP_FRONT),
        (X_SLOPE0, Z_TOP_REAR),
        (X_BACK + CHAMFER_EDGE, Z_TOP_REAR),
        (X_BACK, Z_TOP_REAR - CHAMFER_EDGE),
    ]
    lid = make_extruded_xz_prism("TopLid_Assembled", prof_xz, -Y_HALF, Y_HALF)

    # Round all 4 outer vertical corners cleanly via boolean intersect with full-height rounded XY envelope!
    round_env = make_lofted_z_prism("RoundEnv", [
        (Z_SPLIT - 1.0, rounded_rect_2d(X_BACK, X_FRONT, -Y_HALF, Y_HALF, FILLET_R)),
        (Z_TOP_REAR + 1.0, rounded_rect_2d(X_BACK, X_FRONT, -Y_HALF, Y_HALF, FILLET_R)),
    ])
    apply_boolean(lid, round_env, 'INTERSECT')

    # Inner stepped cavity (follows outer 45-deg slope with uniform 1.68 mm roof wall + 45-deg side fillets for clean bridging!)
    z_in_front = Z_TOP_FRONT - WALL  # 20.72
    z_in_rear = Z_TOP_REAR - WALL    # 33.72
    # Shift slope inward by WALL * sqrt(2) along X for constant 1.68 mm normal roof thickness!
    dx_roof = WALL * 1.414
    cav_xz = [
        (X_BACK + WALL, Z_SPLIT - 1.0),
        (PCB_X1 + 0.55, Z_SPLIT - 1.0),
        (PCB_X1 + 0.55, z_in_front),
        (X_SLOPE1 - dx_roof * 0.5, z_in_front),
        (X_SLOPE0 - dx_roof * 0.5, z_in_rear),
        (X_BACK + WALL, z_in_rear),
    ]
    cav = make_extruded_xz_prism("LidCav", cav_xz, -(PCB_HALF_Y + PCB_CLEAR_XY), PCB_HALF_Y + PCB_CLEAR_XY)
    apply_boolean(lid, cav, 'DIFFERENCE')

    # Carve Front USB-C top bezel match (same bevel top flare as BottomLBody so the seam flows cleanly!)
    _, usbc_bevel = make_usbc_cutters()
    # remove unused slot_obj cleanly
    slot_tmp = bpy.data.objects.get("USBC_Slot")
    if slot_tmp:
        bpy.data.objects.remove(slot_tmp, do_unlink=True)
    # Wait: BottomLBody's usbc_bevel stopped at Z_TOP_FRONT+1; apply only below Z_SPLIT+1.2?
    # Actually at Z_SPLIT=17.40, TopLid sits ABOVE 17.40, and USB_Z_CENTER=12.58+4.00=16.58 < 17.40!
    # At X_FRONT=58.00, the outer bevel flared up to Z=23.4, so matching it slightly on TopLid avoids a shelf at Z=17.4!
    # Let's trim usbc_bevel cleanly from TopLid too so the sculpted front USB-C arch rises smoothly into TopLid!
    apply_boolean(lid, usbc_bevel, 'DIFFERENCE')

    # 4x M3 Bosses (rear ones form clean corner columns inside LidCav) & Screw Counterbores
    for bx, by in M3_BOSSES:
        r_head = M3_HEAD_D * 0.5
        r_shank = M3_SHANK_D * 0.5
        z_top_local = Z_TOP_REAR if bx < 20.0 else Z_TOP_FRONT
        if bx < 20.0:
            boss = make_stepped_bore_z(f"LidBoss_{bx}_{by}", bx, by, [
                (Z_SPLIT, M3_BOSS_R),
                (z_top_local - CHAMFER_EDGE, M3_BOSS_R),
            ])
            apply_boolean(lid, boss, 'UNION')
        bore = make_stepped_bore_z(f"LidScrewHole_{bx}_{by}", bx, by, [
            (Z_SPLIT - 1.0, r_shank),
            (M3_FLANGE_Z, r_shank),
            (M3_FLANGE_Z + (r_head - r_shank), r_head),
            (z_top_local + 1.0, r_head),
        ])
        apply_boolean(lid, bore, 'DIFFERENCE')

    link_to_collection(lid, col_asm)
    return lid


def build_reference_electronics(col_ref):
    pcb = make_box("Ref_CarrierPCB", PCB_X0, PCB_X1, -PCB_HALF_Y, PCB_HALF_Y, PCB_Z0, PCB_Z1)
    usbc = make_box("Ref_J1_USBC", 46.8, 51.0, USB_Y_CENTER - 4.5, USB_Y_CENTER + 4.5, PCB_Z1, PCB_Z1 + 3.16)
    esp = make_box("Ref_U2_WROOM", 23.0, 41.0, -13.5, 6.5, PCB_Z1, PCB_Z1 + 3.20)
    j2_hdr = make_box("Ref_J2_Header", 13.2, 15.8, -4.8, 2.8, PCB_Z1, PCB_Z1 + 2.54)
    j2_dup = make_box("Ref_J2_DuPont", 13.2, 15.8, -4.8, 2.8, PCB_Z1 + 2.54, PCB_Z1 + 16.54)
    sw1 = make_box("Ref_SW1_RST", 41.9, 48.3, 10.3, 14.3, PCB_Z1, PCB_Z1 + 2.50)
    sw2 = make_box("Ref_SW2_BOOT", 13.7, 20.1, 10.3, 14.3, PCB_Z1, PCB_Z1 + 2.50)

    sens_top = make_box("Ref_Sensor_Top", SENS_X0, SENS_X1, -11.4, 11.4, 10.5, 30.0)
    sens_blade = make_box("Ref_Sensor_Blade", SENS_X0, SENS_X1, -10.0, 10.0, -35.0, 10.5)
    jst = make_box("Ref_Sensor_JST", SENS_X0 - 5.2, SENS_X0, -4.5, 4.5, 25.0, 32.5)

    for o in (pcb, usbc, esp, j2_hdr, j2_dup, sw1, sw2, sens_top, sens_blade, jst):
        link_to_collection(o, col_ref)


def create_print_copies(bot_asm, top_asm, col_print):
    bot_p = bot_asm.copy()
    bot_p.data = bot_asm.data.copy()
    bot_p.name = "BottomLBody_Print"
    bot_p.data.transform(Matrix.Translation((-29.0, -23.0, 0.0)))
    link_to_collection(bot_p, col_print)

    top_p = top_asm.copy()
    top_p.data = top_asm.data.copy()
    top_p.name = "TopLid_Print"
    # Print TopLid upright (Z_SPLIT flat on bed Z=0)!
    top_p.data.transform(Matrix.Translation((-29.0, 23.0, -Z_SPLIT)))
    link_to_collection(top_p, col_print)
    return bot_p, top_p


def export_stl_grounded(obj, filepath):
    temp = obj.copy()
    temp.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(temp)
    verts = temp.data.vertices
    xs = [v.co.x for v in verts]
    ys = [v.co.y for v in verts]
    zs = [v.co.z for v in verts]
    temp.data.transform(Matrix.Translation((-0.5 * (min(xs) + max(xs)), -0.5 * (min(ys) + max(ys)), -min(zs))))

    bpy.ops.object.select_all(action='DESELECT')
    temp.select_set(True)
    bpy.context.view_layer.objects.active = temp
    bpy.ops.wm.stl_export(filepath=filepath, export_selected_objects=True)
    bpy.data.objects.remove(temp, do_unlink=True)


def main():
    reset_scene()
    col_asm = get_or_create_collection("Assembled")
    col_print = get_or_create_collection("PrintPlate")
    col_ref = get_or_create_collection("ReferenceBoards")

    bot_asm = build_bottom_body(col_asm)
    top_asm = build_top_lid(col_asm)
    build_reference_electronics(col_ref)
    bot_p, top_p = create_print_copies(bot_asm, top_asm, col_print)

    bot_stl = os.path.join(OUT_DIR, "treeminder_pcb_case_bottom_v2.stl")
    top_stl = os.path.join(OUT_DIR, "treeminder_pcb_case_top_v2.stl")
    plate_stl = os.path.join(OUT_DIR, "treeminder_pcb_case_plate_v2.stl")
    blend_path = os.path.join(OUT_DIR, "treeminder_pcb_case_v2.blend")

    export_stl_grounded(bot_p, bot_stl)
    export_stl_grounded(top_p, top_stl)

    bpy.ops.object.select_all(action='DESELECT')
    bot_p.select_set(True)
    top_p.select_set(True)
    bpy.context.view_layer.objects.active = bot_p
    bpy.ops.wm.stl_export(filepath=plate_stl, export_selected_objects=True)

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("treeminder_pcb_case v2 build complete:", blend_path)


if __name__ == "__main__":
    main()
