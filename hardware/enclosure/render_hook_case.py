import bpy
import math
import os

CWD = os.getcwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, color, rough=0.4, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def stl(path, name, material, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=os.path.join(CWD, path))
    obj = bpy.context.active_object
    obj.name = name
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(material)
    return obj


base_m = mat("BaseTeal", (0.10, 0.38, 0.40))
lid_m = mat("LidBone", (0.82, 0.86, 0.86))
pcb_m = mat("PCB", (0.06, 0.34, 0.16))
probe_m = mat("Probe", (0.08, 0.42, 0.20))
floor_m = mat("Floor", (0.93, 0.94, 0.96))

y_shift = 41.6

stl("treeminder_case_probe_hook_base.stl", "Base", base_m)
stl("pcb_ref.stl", "PCB", pcb_m, loc=(0, y_shift, 0))
stl("probe_ref.stl", "Probe", probe_m, loc=(0, y_shift, 0))
stl("treeminder_case_probe_hook_lid.stl", "Lid", lid_m,
    loc=(-1.5, 35.3 + y_shift, 16.4), rot=(math.pi, 0, 0))

bpy.ops.mesh.primitive_plane_add(size=500, location=(25, 35, -0.05))
bpy.context.active_object.data.materials.append(floor_m)

world = bpy.data.worlds.new("Studio")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.94, 0.95, 0.97, 1.0)
bg.inputs["Strength"].default_value = 0.75


def light(name, loc, energy, size, rot=(0, 0, 0)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.size = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot


light("Key", (80, -70, 120), 70000, 90, (math.radians(40), 0, math.radians(-25)))
light("Fill", (-90, 40, 90), 35000, 100, (math.radians(50), 0, math.radians(60)))
light("Rim", (60, 130, 100), 40000, 90, (math.radians(-50), 0, 0))

cam_data = bpy.data.cameras.new("Cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 105
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (105, -105, 95)
import mathutils
target = mathutils.Vector((28, 35, 8))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.resolution_x = 1600
scene.render.resolution_y = 950
scene.render.filepath = os.path.join(CWD, "hook_case_render.png")
bpy.ops.render.render(write_still=True)
print("Rendered hook_case_render.png")
