"""Verify treeminder_pcb_case_v2 STLs, check assembly + PCB collisions, and render QA views."""

import math
import os
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = r"z:\3dscan\treeminder_pcb_case"
QA_DIR = os.path.join(OUT_DIR, "qa_v2")
os.makedirs(QA_DIR, exist_ok=True)


def analyze_mesh(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    visited = set()
    components = 0
    for v in bm.verts:
        if v.index in visited:
            continue
        components += 1
        stack = [v]
        visited.add(v.index)
        while stack:
            cur = stack.pop()
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in visited:
                    visited.add(ov.index)
                    stack.append(ov)

    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    loose_verts = sum(1 for v in bm.verts if not v.link_edges)
    vol = bm.calc_volume(signed=True)

    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    bbox = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
    dims = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    stats = {
        "components": components,
        "non_manifold": non_manifold,
        "boundary": boundary,
        "loose_verts": loose_verts,
        "volume_mm3": vol,
        "bbox": bbox,
        "dims": dims,
    }
    bm.free()
    return stats


def verify_stl(filepath, expected_components):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=filepath)
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    assert len(objs) == 1
    obj = objs[0]
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    s = analyze_mesh(obj)
    print(f"STL VERIFY [{os.path.basename(filepath)}]: "
          f"dims=({s['dims'][0]:.2f} x {s['dims'][1]:.2f} x {s['dims'][2]:.2f}) mm, "
          f"z_min={s['bbox'][4]:.4f}, z_max={s['bbox'][5]:.4f}, "
          f"comps={s['components']}, non_manifold={s['non_manifold']}, "
          f"boundary={s['boundary']}, loose={s['loose_verts']}, "
          f"vol={s['volume_mm3']:.2f} mm^3")
    assert s["components"] == expected_components
    assert s["non_manifold"] == 0
    assert s["boundary"] == 0
    assert s["loose_verts"] == 0
    assert s["volume_mm3"] > 0.0
    assert abs(s["bbox"][4]) < 1e-3
    return s


def check_collisions():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT_DIR, "treeminder_pcb_case_v2.blend"))
    b_obj = bpy.data.objects["BottomLBody_Assembled"]
    t_obj = bpy.data.objects["TopLid_Assembled"]

    def intersect_vol(obj_a, obj_b, erode=0.0):
        dup = obj_a.copy()
        dup.data = obj_a.data.copy()
        bpy.context.scene.collection.objects.link(dup)
        if erode > 0.0:
            bm = bmesh.new()
            bm.from_mesh(dup.data)
            bm.normal_update()
            for v in bm.verts:
                v.co -= v.normal * erode
            bm.to_mesh(dup.data)
            bm.free()
        mod = dup.modifiers.new("AsmIntersect", 'BOOLEAN')
        mod.operation = 'INTERSECT'
        mod.solver = 'EXACT'
        mod.object = obj_b
        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bm2 = bmesh.new()
        bm2.from_mesh(dup.data)
        vol = abs(bm2.calc_volume(signed=True)) if len(bm2.faces) > 0 else 0.0
        n_verts = len(bm2.verts)
        bm2.free()
        bpy.data.objects.remove(dup, do_unlink=True)
        return n_verts, vol

    nv, vol = intersect_vol(b_obj, t_obj, erode=0.02)
    print(f"ASSEMBLED COLLISION CHECK (Bottom vs Top): overlap_verts={nv}, overlap_vol={vol:.4f} mm^3")
    assert vol < 1e-2, f"Collision between Bottom & Top: {vol}"

    for ref_obj in bpy.data.collections["ReferenceBoards"].objects:
        if ref_obj.name == "Ref_Sensor_Blade":
            continue  # Blade exits bottom slot intentionally
        for case_part in (b_obj, t_obj):
            r_nv, r_vol = intersect_vol(case_part, ref_obj, erode=0.02)
            assert r_vol < 1e-2, f"Collision {case_part.name} vs {ref_obj.name}: {r_vol:.4f}"
    print("ELECTRONICS CLEARANCE CHECK: 0 collisions with PCB, USB-C, ESP32-C3, J2 DuPont, SW1/SW2, Sensor Top & JST.")


def setup_render_scene():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = 'PNG'

    world = bpy.data.worlds.new("QAWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.18, 0.20, 0.22, 1.0)
        bg.inputs[1].default_value = 1.0

    for name, rot_deg, energy in (
        ("KeyLight", (45, 0, -35), 2.8),
        ("FillLight", (-35, 0, 145), 1.4),
        ("RimLight", (65, 0, 120), 1.0),
    ):
        ldata = bpy.data.lights.new(name, type='SUN')
        ldata.energy = energy
        lobj = bpy.data.objects.new(name, ldata)
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lobj)


def assign_material(obj, name, color):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = 0.45
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def render_camera(name, loc, target, out_png, ortho_scale=None):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new(name, cam_data)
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
    verify_stl(os.path.join(OUT_DIR, "treeminder_pcb_case_bottom_v2.stl"), 1)
    verify_stl(os.path.join(OUT_DIR, "treeminder_pcb_case_top_v2.stl"), 1)
    verify_stl(os.path.join(OUT_DIR, "treeminder_pcb_case_plate_v2.stl"), 2)
    check_collisions()

    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT_DIR, "treeminder_pcb_case_v2.blend"))
    setup_render_scene()

    for obj in bpy.data.objects:
        if obj.type != 'MESH':
            continue
        if "BottomLBody" in obj.name:
            assign_material(obj, "MatBot", (0.22, 0.52, 0.85, 1.0))
        elif "TopLid" in obj.name:
            assign_material(obj, "MatTop", (0.88, 0.52, 0.20, 1.0))
        elif obj.name.startswith("Ref_"):
            assign_material(obj, "MatRef", (0.18, 0.72, 0.35, 1.0))

    # 1. PrintPlate view
    bpy.data.collections["Assembled"].hide_render = True
    bpy.data.collections["PrintPlate"].hide_render = False
    bpy.data.collections["ReferenceBoards"].hide_render = True
    render_camera(
        "CamPlate",
        loc=(65.0, -72.0, 92.0),
        target=(0.0, 0.0, 8.0),
        out_png=os.path.join(QA_DIR, "qa_pcb_print_plate_v2.png"),
    )

    # 2. Assembled Iso
    bpy.data.collections["Assembled"].hide_render = False
    bpy.data.collections["PrintPlate"].hide_render = True
    bpy.data.collections["ReferenceBoards"].hide_render = False
    render_camera(
        "CamIsoUSBC",
        loc=(115.0, -72.0, 62.0),
        target=(28.0, 0.0, 15.0),
        out_png=os.path.join(QA_DIR, "qa_pcb_assembled_usbc_iso_v2.png"),
    )

    # 3. Open BottomLBody + Ref Boards view
    bpy.data.objects["TopLid_Assembled"].hide_render = True
    render_camera(
        "CamOpenBot",
        loc=(85.0, -58.0, 72.0),
        target=(28.0, 0.0, 14.0),
        out_png=os.path.join(QA_DIR, "qa_pcb_open_bottom_fit_v2.png"),
    )
    bpy.data.objects["TopLid_Assembled"].hide_render = False

    # 4. Longitudinal section at Y = -3.5 mm
    cut_objs = []
    for src_name in ("BottomLBody_Assembled", "TopLid_Assembled"):
        src = bpy.data.objects[src_name]
        dup = src.copy()
        dup.data = src.data.copy()
        bpy.context.scene.collection.objects.link(dup)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x = -5.0 if v.co.x < 0 else 65.0
            v.co.y = -30.0 if v.co.y < 0 else -3.5
            v.co.z = -5.0 if v.co.z < 0 else 45.0
        cm = bpy.data.meshes.new("CutY")
        bm.to_mesh(cm)
        bm.free()
        cobj = bpy.data.objects.new("CutY", cm)
        bpy.context.scene.collection.objects.link(cobj)
        mod = dup.modifiers.new("SliceY", 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.solver = 'EXACT'
        mod.object = cobj
        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cobj, do_unlink=True)
        cut_objs.append(dup)

    bpy.data.collections["Assembled"].hide_render = True
    render_camera(
        "CamSectionY",
        loc=(29.0, -90.0, 17.5),
        target=(29.0, -3.5, 17.5),
        out_png=os.path.join(QA_DIR, "qa_pcb_section_longitudinal_v2.png"),
        ortho_scale=70.0,
    )
    for o in cut_objs:
        bpy.data.objects.remove(o, do_unlink=True)

    print("treeminder_pcb_case v2 QA complete.")


if __name__ == "__main__":
    main()
