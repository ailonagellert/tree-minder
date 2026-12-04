import bpy
import math
import os
from mathutils import Euler

SCRATCH = os.getcwd()
WORK = os.getcwd()

# Clear scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# Render settings (Cycles CPU for crisp shadows/translucency)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 950
scene.render.filepath = os.path.join(WORK, "probe_case_render.png")

# World background (soft studio light gray)
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.93, 0.94, 0.96, 1.0)
bg.inputs["Strength"].default_value = 0.9

def make_mat(name, color, roughness=0.38, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat

mat_base   = make_mat("BaseBlue",   (0.14, 0.36, 0.58), roughness=0.42)
mat_lid    = make_mat("LidSlate",   (0.76, 0.80, 0.84), roughness=0.35, alpha=0.88)
mat_lid_op = make_mat("LidOpaque",  (0.76, 0.80, 0.84), roughness=0.35)
mat_pcb    = make_mat("PCBGreen",   (0.08, 0.42, 0.16), roughness=0.35)
mat_probe  = make_mat("ProbeDark",  (0.06, 0.08, 0.10), roughness=0.32)
mat_gold   = make_mat("GoldCopper", (0.78, 0.62, 0.24), roughness=0.25, metallic=0.7)
mat_floor  = make_mat("FloorMat",   (0.88, 0.89, 0.91), roughness=0.85)
mat_wire_r = make_mat("WireRed",    (0.78, 0.14, 0.14), roughness=0.45)
mat_wire_b = make_mat("WireBlk",    (0.12, 0.12, 0.14), roughness=0.45)
mat_wire_y = make_mat("WireYel",    (0.85, 0.68, 0.12), roughness=0.45)
mat_coupon = make_mat("CouponTeal", (0.18, 0.52, 0.52), roughness=0.42)

def import_stl(path, name, mat, loc=(0,0,0), rot=(0,0,0)):
    bpy.ops.wm.stl_import(filepath=path)
    obj = bpy.context.active_object
    obj.name = name
    obj.location = loc
    obj.rotation_euler = Euler(rot, 'XYZ')
    obj.data.materials.append(mat)
    return obj

def make_wire(name, pts, mat, radius=0.00065):
    curve_data = bpy.data.curves.new(name=name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new('NURBS')
    spline.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        spline.points[i].co = (p[0], p[1], p[2], 1.0)
    spline.use_endpoint_u = True
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

# NOTE: Blender STL import treats 1 unit = 1 meter if default, scale 0.001 or keep 1 unit = 1 mm!
# Let's keep 1 Blender unit = 1 mm directly (so scale = 1.0) and adjust curve radius in mm!
# In assembly coordinates:
# base_print() shifted Y by +41.60 mm so Y=0..75.40 (main PCB (0,0) is at X=1.9, Y=41.6+1.9=43.5)
# lid_print() was shifted by X+1.5, Y=33.8+1.5=35.3, Z=16.4 rotated 180 deg around X.
# Wait: easier to compute exact assembly offset for lid_print():
# In lid_print(): point (x_a, y_a, z_a) -> (x_a + 1.5, 35.3 - y_a, 16.4 - z_a).
# To put lid_print() back into base_print() assembly frame (where base was shifted Y +41.6):
# Rotate lid_print() by +180 deg around X: (X, Y, Z) -> (X, -Y, -Z).
# Then translate by (-1.5, 35.3 + 41.6, 16.4) = (-1.5, 76.9, 16.4)!
# Let's verify: (x_a+1.5, 35.3-y_a, 16.4-z_a) -> rotX(180) -> (x_a+1.5, y_a-35.3, z_a-16.4)
# + (-1.5, 76.9, 16.4) = (x_a, y_a + 41.6, z_a) -> EXACT match with base_print()!

y_shift = 41.60

# === GROUP 1 (LEFT): Exploded Assembly ===
gx1 = -52.0
import_stl(os.path.join(WORK, "treeminder_case_probe_base.stl"), "Exploded_Base", mat_base, loc=(gx1, 0, 0))
import_stl(os.path.join(SCRATCH, "pcb_ref.stl"), "Exploded_PCB", mat_pcb, loc=(gx1, y_shift, 0))
import_stl(os.path.join(SCRATCH, "probe_ref.stl"), "Exploded_Probe", mat_probe, loc=(gx1, y_shift, 0))
# Exploded lid lifted +22 mm in Z
import_stl(os.path.join(WORK, "treeminder_case_probe_lid.stl"), "Exploded_Lid", mat_lid,
           loc=(gx1 - 1.5, 35.3 + y_shift, 16.4 + 22.0), rot=(math.pi, 0, 0))

# 3 internal wires from Probe JST (X=21.4, Y=y_shift-16.0, Z=6.3) through curl bay & saddle (X=38.5, Y=y_shift+0.8, Z=9.2) to J2 (X=37.9, Y=y_shift+17.9, Z=8.5)
for idx, (dx, dz, mat) in enumerate([(-1.2, 0.0, mat_wire_r), (0.0, 0.5, mat_wire_y), (1.2, 0.0, mat_wire_b)]):
    pts = [
        (gx1 + 21.4 + dx, y_shift - 15.5, 6.2 + dz),
        (gx1 + 22.0 + dx, y_shift - 9.0,  7.0 + dz),
        (gx1 + 31.5 + dx*0.6, y_shift - 4.0, 8.2 + dz),
        (gx1 + 38.5 + dx*0.4, y_shift + 0.8, 8.8 + dz),
        (gx1 + 39.2 + dx*0.4, y_shift + 7.5, 8.6 + dz),
        (gx1 + 38.2 + dx*0.4, y_shift + 17.9 + idx*1.5 - 1.5, 7.6),
    ]
    make_wire(f"Wire_{idx}", pts, mat, radius=0.65)

# === GROUP 2 (RIGHT): Closed Assembled Case + Blade Exiting ===
gx2 = 18.0
import_stl(os.path.join(WORK, "treeminder_case_probe_base.stl"), "Closed_Base", mat_base, loc=(gx2, 0, 0))
import_stl(os.path.join(SCRATCH, "pcb_ref.stl"), "Closed_PCB", mat_pcb, loc=(gx2, y_shift, 0))
import_stl(os.path.join(SCRATCH, "probe_ref.stl"), "Closed_Probe", mat_probe, loc=(gx2, y_shift, 0))
import_stl(os.path.join(WORK, "treeminder_case_probe_lid.stl"), "Closed_Lid", mat_lid_op,
           loc=(gx2 - 1.5, 35.3 + y_shift, 16.4), rot=(math.pi, 0, 0))

# === GROUP 3 (FAR RIGHT): Fit Coupon ===
gx3 = 82.0
import_stl(os.path.join(WORK, "treeminder_case_probe_coupon.stl"), "Fit_Coupon", mat_coupon, loc=(gx3, 18.0, 0))

# Keep only the closed assembly panel for a clear view.
for obj in list(bpy.data.objects):
    if obj.name.startswith("Exploded_") or obj.name.startswith("Wire_") or obj.name == "Fit_Coupon":
        bpy.data.objects.remove(obj, do_unlink=True)

# Ground plane (slightly below Z=0)
bpy.ops.mesh.primitive_plane_add(size=800, location=(25, 20, -0.05))
plane = bpy.context.active_object
plane.data.materials.append(mat_floor)

# Studio lighting
def add_light(name, ltype, loc, rot, energy, size=100):
    ld = bpy.data.lights.new(name=name, type=ltype)
    ld.energy = energy
    if ltype == 'AREA':
        ld.size = size
    lo = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = Euler(rot, 'XYZ')

add_light("KeyLight",  'AREA', (60, -140, 160), (math.radians(48), 0, math.radians(15)), 450000, size=120)
add_light("FillLight", 'AREA', (-140, -60, 110), (math.radians(55), 0, math.radians(-55)), 220000, size=140)
add_light("RimLight",  'AREA', (40, 160, 120),  (math.radians(-50), 0, 0), 180000, size=120)

# Camera (3/4 isometric-style angle looking from front-left-above so blade exit & internal bays are clear)
cam_data = bpy.data.cameras.new("Camera")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 96.0
cam_obj = bpy.data.objects.new("Camera", cam_data)
bpy.context.collection.objects.link(cam_obj)
scene.camera = cam_obj

cam_loc = (-55.0, -105.0, 90.0)
target  = (39.0, 38.0, 8.0)
cam_obj.location = cam_loc
direction = (target[0]-cam_loc[0], target[1]-cam_loc[1], target[2]-cam_loc[2])
# Aim camera via track_to constraint
empty_tgt = bpy.data.objects.new("Target", None)
bpy.context.collection.objects.link(empty_tgt)
empty_tgt.location = target
con = cam_obj.constraints.new(type='TRACK_TO')
con.target = empty_tgt
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'

bpy.ops.render.render(write_still=True)
print("Rendered successfully to", scene.render.filepath)
