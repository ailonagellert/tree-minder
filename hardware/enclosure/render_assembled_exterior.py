import bpy
import math
import os

CWD = os.getcwd()
bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.4, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def import_stl(path, name, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=os.path.join(CWD, path))
    obj = bpy.context.active_object
    obj.name = name
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    return obj


def add_box(name, x0, y0, z0, x1, y1, z1, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (x1 - x0, y1 - y0, z1 - z0)
    obj.data.materials.append(mat)
    return obj


def add_cable(name, points, radius, mat):
    curve = bpy.data.curves.new(name, type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 20
    curve.bevel_depth = radius
    curve.bevel_resolution = 5
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, pt in zip(spline.points, points):
        p.co = (*pt, 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_text(name, text, loc, size, mat):
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = text
    curve.size = size
    curve.extrude = 0.05
    obj = bpy.data.objects.new(name, curve)
    obj.location = loc
    obj.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


mat_base = make_mat("BaseTeal", (0.10, 0.38, 0.40), 0.45)
mat_lid = make_mat("LidBone", (0.82, 0.86, 0.86), 0.42)
mat_usbc = make_mat("USBC_Metal", (0.70, 0.72, 0.74), 0.22, 0.85)
mat_cable = make_mat("CableBlack", (0.06, 0.07, 0.08), 0.6)
mat_probe = make_mat("ProbeGreen", (0.08, 0.42, 0.20), 0.55)
mat_probe_tip = make_mat("ProbeTip", (0.13, 0.52, 0.28), 0.5)
mat_floor = make_mat("StudioFloor", (0.93, 0.94, 0.96), 0.85)
mat_text = make_mat("LabelInk", (0.15, 0.25, 0.27), 0.7)

import_stl("treeminder_case_base.stl", "Base", mat_base, loc=(0, 0, 0))
import_stl("treeminder_case_lid.stl", "Lid", mat_lid, loc=(-1.5, 35.3, 11.4), rot=(math.pi, 0, 0))

# USB-C plug and cable, entering the left side.
add_box("USB_Plug", -8.0, 14.0, 5.0, 0.8, 19.0, 9.5, mat_usbc)
add_box("USB_Plug_Tongue", -5.5, 15.3, 6.1, 1.0, 17.7, 8.4, mat_usbc)
add_cable("USB_Cable", [(-8.0, 16.5, 7.2), (-16.0, 16.5, 6.5), (-26.0, 11.0, 3.0)], 1.6, mat_cable)

# Probe cable exits the right-side slot and reaches the probe board.
add_cable("Probe_Cable", [
    (42.2, 17.8, 7.6),
    (50.0, 17.8, 7.6),
    (54.0, 12.0, 5.0),
    (60.0, 6.0, 1.4),
], 1.35, mat_cable)
add_box("Probe_Board", 60.0, 1.0, 0.4, 100.0, 11.0, 1.4, mat_probe)
add_box("Probe_Tip", 88.0, 1.4, 0.3, 100.0, 10.6, 1.5, mat_probe_tip)

bpy.ops.mesh.primitive_plane_add(size=500.0, location=(40.0, 10.0, -0.05))
bpy.context.active_object.data.materials.append(mat_floor)

world = bpy.data.worlds.new("Studio")
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.94, 0.95, 0.97, 1.0)
bg.inputs["Strength"].default_value = 0.7


def add_light(name, kind, loc, energy, size, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, type=kind)
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(name, object_data=ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = rot


add_light("Key", "AREA", (10, -80, 120), 70000, 85, (math.radians(40), 0, math.radians(-15)))
add_light("Fill", "AREA", (120, -40, 80), 35000, 95, (math.radians(55), 0, math.radians(45)))
add_light("Rim", "AREA", (70, 100, 90), 40000, 85, (math.radians(-50), 0, 0))

cam_data = bpy.data.cameras.new("Cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 135.0
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (45.0, -95.0, 85.0)
import mathutils
target = mathutils.Vector((45.0, 10.0, 7.0))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.camera = cam

add_text("Label_USB", "USB power", (-18.0, -16.0, 0.2), 3.5, mat_text)
add_text("Label_Probe", "capacitive probe", (61.0, -16.0, 0.2), 3.5, mat_text)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.resolution_x = 1600
scene.render.resolution_y = 950
scene.render.filepath = os.path.join(CWD, "assembled.png")
bpy.ops.render.render(write_still=True)
print("Rendered assembled.png")
