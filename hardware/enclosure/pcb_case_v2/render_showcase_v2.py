"""Render product preview visualizations of slim stepped treeminder_pcb_case v2
mounted on a Christmas tree stand rim, basin view, and exploded view."""

import math
import os
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = r"z:\3dscan\treeminder_pcb_case"
PREVIEW_DIR = os.path.join(OUT_DIR, "preview_v2")
os.makedirs(PREVIEW_DIR, exist_ok=True)

M3_BOSSES = (
    (3.70, -13.10),
    (3.70, 13.10),
    (54.30, -13.20),
    (54.30, 13.20),
)


def make_material(name, base_color, roughness=0.42, metallic=0.0, transmission=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = transmission
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
    return mat


def assign_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def make_cyl(name, loc, radius, height, segs=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=radius, depth=height, location=(loc[0], loc[1], loc[2] + height * 0.5))
    obj = bpy.context.active_object
    obj.name = name
    return obj


def add_m3_screws(col):
    steel = make_material("StainlessSteel", (0.76, 0.78, 0.81), roughness=0.22, metallic=0.95)
    dark_hex = make_material("ScrewSocket", (0.12, 0.13, 0.15), roughness=0.4, metallic=0.8)
    screws = []
    for i, (bx, by) in enumerate(M3_BOSSES):
        # Socket head sits flush on Z_FLANGE_Z = 20.20, height = 2.8 mm (below Z_TOP_FRONT=23.40)
        head = make_cyl(f"M3Screw_{i}", (bx, by, 20.20), 2.65, 2.8, segs=32)
        assign_mat(head, steel)
        hex_in = make_cyl(f"M3Hex_{i}", (bx, by, 22.85), 1.30, 0.25, segs=6)
        assign_mat(hex_in, dark_hex)
        for o in (head, hex_in):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            screws.append(o)
    return screws


def add_tree_stand_rim(col):
    rim_mat = make_material("TreeStandPlastic", (0.04, 0.16, 0.07), roughness=0.52)
    water_mat = make_material("StandWater", (0.06, 0.30, 0.38), roughness=0.08, transmission=0.68, alpha=0.72)

    cx = -140.0
    r_inner = 153.5
    r_outer = 161.8
    z_bot = -35.0
    z_top = 7.60
    r_lip = 1.60

    bm = bmesh.new()
    segs_a = 28
    a0, a1 = -0.22, 0.34
    rings = []
    prof = [
        (r_inner, z_bot),
        (r_outer, z_bot),
        (r_outer, z_top - r_lip),
        (r_outer - 0.6, z_top),
        (r_inner + 0.6, z_top),
        (r_inner, z_top - r_lip),
    ]
    for i in range(segs_a + 1):
        a = a0 + (a1 - a0) * (i / segs_a)
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((cx + pr * ca, pr * sa, pz)) for pr, pz in prof])

    n_p = len(prof)
    for i in range(segs_a):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n_p):
            jn = (j + 1) % n_p
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("TreeStandRim")
    bm.to_mesh(mesh)
    bm.free()
    rim_obj = bpy.data.objects.new("TreeStandRim", mesh)
    col.objects.link(rim_obj)
    assign_mat(rim_obj, rim_mat)

    bm_w = bmesh.new()
    w_rings = []
    w_prof = [(125.0, z_bot + 1.0), (r_inner - 0.1, z_bot + 1.0), (r_inner - 0.1, -4.0), (125.0, -4.0)]
    for i in range(segs_a + 1):
        a = a0 + (a1 - a0) * (i / segs_a)
        ca, sa = math.cos(a), math.sin(a)
        w_rings.append([bm_w.verts.new((cx + pr * ca, pr * sa, pz)) for pr, pz in w_prof])
    for i in range(segs_a):
        r0, r1 = w_rings[i], w_rings[i + 1]
        for j in range(4):
            jn = (j + 1) % 4
            bm_w.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    bm_w.faces.new(list(reversed(w_rings[0])))
    bm_w.faces.new(w_rings[-1])
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    w_mesh = bpy.data.meshes.new("StandWater")
    bm_w.to_mesh(w_mesh)
    bm_w.free()
    w_obj = bpy.data.objects.new("StandWater", w_mesh)
    col.objects.link(w_obj)
    assign_mat(w_obj, water_mat)
    return rim_obj, w_obj


def setup_studio(bg_color=(0.30, 0.32, 0.35)):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = 'PNG'

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_color, 1.0)
        bg.inputs[1].default_value = 0.90

    for name, rot_deg, energy in (
        ("StudioKeySun", (52, 10, -40), 2.8),
        ("StudioFillSun", (40, -15, 130), 1.4),
        ("StudioRimSun", (75, 0, -160), 1.2),
    ):
        ldata = bpy.data.lights.new(name, type='SUN')
        ldata.energy = energy
        lobj = bpy.data.objects.new(name, ldata)
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lobj)


def render_cam(loc, target, out_png, lens=50.0):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = lens
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam_obj
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT_DIR, "treeminder_pcb_case_v2.blend"))
    setup_studio()

    for obj in list(bpy.data.collections["PrintPlate"].objects):
        obj.hide_render = True
        obj.hide_viewport = True

    case_mat = make_material("EvergreenPETG", (0.09, 0.24, 0.14), roughness=0.40)
    lid_mat = make_material("EvergreenLid", (0.11, 0.29, 0.17), roughness=0.38)
    pcb_mat = make_material("CarrierPCB", (0.05, 0.22, 0.10), roughness=0.35)
    shield_mat = make_material("RFShield", (0.72, 0.74, 0.76), roughness=0.26, metallic=0.90)
    black_mat = make_material("BlackPlastic", (0.08, 0.09, 0.10), roughness=0.55)
    jst_mat = make_material("WhiteJST", (0.86, 0.85, 0.82), roughness=0.45)
    probe_mat = make_material("SensorFR4", (0.07, 0.08, 0.09), roughness=0.38)

    bot = bpy.data.objects["BottomLBody_Assembled"]
    top = bpy.data.objects["TopLid_Assembled"]
    assign_mat(bot, case_mat)
    assign_mat(top, lid_mat)

    assign_mat(bpy.data.objects["Ref_CarrierPCB"], pcb_mat)
    assign_mat(bpy.data.objects["Ref_J1_USBC"], shield_mat)
    assign_mat(bpy.data.objects["Ref_U2_WROOM"], shield_mat)
    assign_mat(bpy.data.objects["Ref_J2_Header"], black_mat)
    assign_mat(bpy.data.objects["Ref_J2_DuPont"], black_mat)
    assign_mat(bpy.data.objects["Ref_SW1_RST"], black_mat)
    assign_mat(bpy.data.objects["Ref_SW2_BOOT"], black_mat)
    assign_mat(bpy.data.objects["Ref_Sensor_Top"], probe_mat)
    assign_mat(bpy.data.objects["Ref_Sensor_Blade"], probe_mat)
    assign_mat(bpy.data.objects["Ref_Sensor_JST"], jst_mat)

    col_props = bpy.data.collections.new("ShowcaseProps")
    bpy.context.scene.collection.children.link(col_props)
    screws = add_m3_screws(col_props)
    rim_obj, water_obj = add_tree_stand_rim(col_props)

    # 1. Mounted on Tree Stand Rim (Outer USB-C + Stepped Sleek Profile)
    render_cam(
        (115, -125, 58),
        (22, -2, 6),
        os.path.join(PREVIEW_DIR, "showcase_v2_mounted_rim.png"),
        lens=48.0,
    )

    # 2. Basin-Side Water View (Slim tapered drop-leg & probe blade entering water)
    render_cam(
        (-75, -120, 36),
        (18, 0, -2),
        os.path.join(PREVIEW_DIR, "showcase_v2_basin_probe.png"),
        lens=46.0,
    )

    # 3. Exploded Internals View
    rim_obj.hide_render = True
    water_obj.hide_render = True
    top.location.z += 30.0
    for s in screws:
        s.location.z += 48.0
    for name in ("Ref_CarrierPCB", "Ref_J1_USBC", "Ref_U2_WROOM", "Ref_J2_Header", "Ref_J2_DuPont", "Ref_SW1_RST", "Ref_SW2_BOOT"):
        bpy.data.objects[name].location.z += 15.0
    for name in ("Ref_Sensor_Top", "Ref_Sensor_Blade", "Ref_Sensor_JST"):
        bpy.data.objects[name].location.z += 7.0

    render_cam(
        (150, -135, 108),
        (28, 0, 26),
        os.path.join(PREVIEW_DIR, "showcase_v2_exploded_internals.png"),
        lens=44.0,
    )
    print("Showcase v2 preview renders complete.")


if __name__ == "__main__":
    main()
