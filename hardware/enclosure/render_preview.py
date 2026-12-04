import bpy
import math
import os

CWD = os.getcwd()
# Clear default scene
bpy.ops.wm.read_factory_settings(use_empty=True)

def make_mat(name, color, roughness=0.4, metallic=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat

def import_stl(path, name, mat, loc=(0,0,0), rot=(0,0,0)):
    bpy.ops.wm.stl_import(filepath=os.path.join(CWD, path))
    obj = bpy.context.active_object
    obj.name = name
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    return obj

def add_box(name, x0, y0, z0, x1, y1, z1, mat, ox=0.0, oy=0.0, oz=0.0):
    cx = ox + (x0 + x1) / 2.0
    cy = oy + (y0 + y1) / 2.0
    cz = oz + (z0 + z1) / 2.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (x1 - x0, y1 - y0, z1 - z0)
    obj.data.materials.append(mat)
    return obj

mat_base   = make_mat("BasePLA",   (0.16, 0.40, 0.65), roughness=0.45)
mat_lid    = make_mat("LidPLA",    (0.76, 0.80, 0.85), roughness=0.42)
mat_coupon = make_mat("CouponPLA", (0.20, 0.56, 0.48), roughness=0.45)
mat_pcb    = make_mat("PCB_FR4",   (0.06, 0.36, 0.14), roughness=0.55)
mat_shield = make_mat("RF_Shield", (0.72, 0.74, 0.76), roughness=0.25, metallic=0.85)
mat_dark   = make_mat("DarkPlastic",(0.10, 0.10, 0.12), roughness=0.50)
mat_usbc   = make_mat("USBC_Metal",(0.68, 0.70, 0.72), roughness=0.25, metallic=0.85)
mat_ant    = make_mat("AntennaKeepout", (0.95, 0.52, 0.08), roughness=0.35, alpha=0.45)
mat_smd    = make_mat("SMD_Body",  (0.55, 0.38, 0.22), roughness=0.45)
mat_floor  = make_mat("StudioFloor",(0.93, 0.94, 0.96), roughness=0.85)

# --- Left: Exploded Assembly at origin ---
# Base tray (0..42.8 x 0..33.8 x 0..8.8)
import_stl("treeminder_case_base.stl", "Base_Asm", mat_base, loc=(0, 0, 0))

# PCB & actual component keepouts lifted slightly above seat (z_pcb_bot=3.6 -> +8.0 mm exploded)
pcb_ox, pcb_oy, pcb_oz = 1.9, 1.9, 12.0
def px(kx): return kx - 100.0
def py(ky): return 130.0 - ky

add_box("PCB_Substrate", 0, 0, 0, 39.0, 30.0, 1.6, mat_pcb, pcb_ox, pcb_oy, pcb_oz)
# U2 shield + antenna PCB + translucent antenna keepout
add_box("U2_Shield", px(109.5), py(121.5), 1.6, px(127.5), py(107.5), 4.8, mat_shield, pcb_ox, pcb_oy, pcb_oz)
add_box("U2_AntPCB", px(109.5), py(107.5), 1.6, px(127.5), py(101.5), 2.4, mat_dark, pcb_ox, pcb_oy, pcb_oz)
add_box("Ant_Keepout", px(108.5), py(107.5), 1.6, px(128.5), py(101.0), 4.8, mat_ant, pcb_ox, pcb_oy, pcb_oz)
# J1 USB-C (with 0.475mm overhang)
add_box("J1_USBC", px(99.525), py(119.77), 1.6, px(106.88), py(110.83), 4.86, mat_usbc, pcb_ox, pcb_oy, pcb_oz)
# J2 Probe header base + trimmed/low-profile pins
add_box("J2_Header", px(134.73), py(117.85), 1.6, px(137.27), py(110.23), 4.14, mat_dark, pcb_ox, pcb_oy, pcb_oz)
# SW1 & SW2 switches
for idx, kx in enumerate([105.4, 133.6]):
    add_box(f"SW{idx+1}_Body", px(kx-3.05), py(129.15), 1.6, px(kx+3.05), py(125.45), 3.1, mat_shield, pcb_ox, pcb_oy, pcb_oz)
    add_box(f"SW{idx+1}_Act",  px(kx-1.35), py(127.95), 3.1, px(kx+1.35), py(126.65), 4.1, mat_dark, pcb_ox, pcb_oy, pcb_oz)
# Key passives & ICs (C4, C5, R3, U1, U3)
add_box("C4", px(103.7), py(102.9), 1.6, px(105.3), py(102.1), 2.5, mat_smd, pcb_ox, pcb_oy, pcb_oz)
add_box("C5", px(105.5), py(108.75), 1.6, px(106.5), py(108.25), 2.2, mat_smd, pcb_ox, pcb_oy, pcb_oz)
add_box("R3", px(105.73), py(106.73), 1.6, px(106.27), py(105.67), 2.1, mat_dark, pcb_ox, pcb_oy, pcb_oz)
add_box("U3", px(112.7), py(128.45), 1.6, px(114.3), py(125.55), 2.8, mat_dark, pcb_ox, pcb_oy, pcb_oz)
add_box("U1", px(121.7), py(128.75), 1.6, px(123.3), py(125.85), 2.8, mat_dark, pcb_ox, pcb_oy, pcb_oz)

# Lid in assembly orientation (flip back 180 deg around X, positioned at exploded Z)
# Printed lid has bbox [0..45.8] x [0..36.8] x [0..7.6]. Rotating 180 around X puts y->-y, z->-z.
# So location=(-1.5, 35.3, 30.0) aligns lid over base at Z_lid_top=30.0.
import_stl("treeminder_case_lid.stl", "Lid_Asm", mat_lid, loc=(-1.5, 35.3, 30.0), rot=(math.pi, 0, 0))

# --- Right: Print-bed orientation parts (Inverted Lid showing bosses + Fit Coupon) ---
import_stl("treeminder_case_lid.stl", "Lid_Print", mat_lid, loc=(56.0, -1.5, 0.0))
import_stl("treeminder_fit_coupon.stl", "Fit_Coupon", mat_coupon, loc=(57.5, 42.0, 0.0))

# Studio ground plane
bpy.ops.mesh.primitive_plane_add(size=600.0, location=(50.0, 30.0, -0.05))
floor = bpy.context.active_object
floor.data.materials.append(mat_floor)

# Lighting (soft studio 3-point)
world = bpy.data.worlds.new("Studio")
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.94, 0.95, 0.97, 1.0)
bg.inputs["Strength"].default_value = 0.7

def add_light(name, kind, loc, energy, size=40.0, rot=(0,0,0)):
    ld = bpy.data.lights.new(name=name, type=kind)
    ld.energy = energy
    if kind == 'AREA': ld.size = size
    lo = bpy.data.objects.new(name=name, object_data=ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = rot

add_light("Key",  'AREA', (10, -70, 120), 65000, size=80, rot=(math.radians(40), 0, math.radians(-15)))
add_light("Fill", 'AREA', (130, -40, 80), 30000, size=90, rot=(math.radians(55), 0, math.radians(45)))
add_light("Rim",  'AREA', (50, 110, 90),  35000, size=80, rot=(math.radians(-50), 0, 0))

# Camera aimed at the two groups (exploded assembly left + print parts right)
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 45.0
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (52.0, -98.0, 96.0)
# Point at (49.0, 26.0, 12.0)
import mathutils
target = mathutils.Vector((49.0, 26.0, 12.0))
direction = target - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = cam

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.render.resolution_x = 1600
scene.render.resolution_y = 950
scene.render.filepath = os.path.join(CWD, "render.png")
bpy.ops.render.render(write_still=True)
print("Rendered render.png successfully")
