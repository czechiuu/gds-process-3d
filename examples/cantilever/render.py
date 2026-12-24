"""Blender 4.3 background script for the synthetic cantilever only."""

import hashlib
import json
import sys
from pathlib import Path
from shutil import copyfile

import bmesh
import bpy
from mathutils import Vector, geometry

args = sys.argv[sys.argv.index("--") + 1 :]
root = Path(args[0]).resolve()
quality = "--draft" not in args


def read(name):
    return json.loads((root / (name + ".json")).read_text(encoding="utf8"))


audit = read("audit")
plan = read("process_plan")
states = read("process_states")
assert (
    audit["source_sha256"]
    == plan["source"]["gds_sha256"]
    == hashlib.sha256((root / "cantilever.gds").read_bytes()).hexdigest()
)
assert (
    plan["source"] == states["source"]
    and audit["selected_cell"] == plan["source"]["cell"] == "MEMS_CANTILEVER"
)
assert audit["layers"]["4/0"]["hole_count"] == 20
for name in ["cantilever.blend", "overview.svg", *(f"step-{i:02}.png" for i in range(1, 6))]:
    if (root / name).exists():
        raise FileExistsError(f"Output already exists: {root / name}")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "Cantilever | frames 1–4 process, 5 exploded"
scene.render.engine = "CYCLES"
scene.cycles.samples = 128 if quality else 4
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 5
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.019
scene.render.resolution_x = 1600 if quality else 800
scene.render.resolution_y = 1040 if quality else 520
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.15
world = bpy.data.worlds.new("Studio")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.85, 0.9, 1, 1)
bg.inputs[1].default_value = 0.63


def point(o, p):
    o.rotation_euler = (Vector(p) - o.location).to_track_quat("-Z", "Y").to_euler()


def area(name, pos, power, size, color):
    lamp = bpy.data.lights.new(name, "AREA")
    lamp.energy = power
    lamp.shape = "DISK"
    lamp.size = size
    lamp.color = color
    ob = bpy.data.objects.new(name, lamp)
    scene.collection.objects.link(ob)
    ob.location = pos
    point(ob, (0, 0, 1))


area("Key", (-10, -12, 30), 8200, 22, (1, 0.969, 0.93))
area("Strip", (16, 20, 22), 6500, 18, (1, 0.97, 0.88))
area("Fill", (24, -3, 12), 5800, 14, (0.76, 0.9, 1))
cam = bpy.data.cameras.new("Ortho")
view = bpy.data.objects.new("Ortho", cam)
scene.collection.objects.link(view)
cam.type = "ORTHO"
scene.camera = view
palette = {
    "substrate": ((0.50, 0.57, 0.65), 0.36, 0.32),
    "anchor": ((0.075, 0.155, 0.26), 0.30, 0.27),
    "spacer": ((0.89, 0.158, 0.046), 0.20, 0.30),
    "beam": ((0.015, 0.301, 0.37), 0.42, 0.27),
    "trace": ((0.99, 0.51, 0.072), 0.77, 0.26),
}


def make(part):
    key = part["id"]
    layer = part["source"]["layer_key"]
    (polygon,) = audit["layers"][layer]["polygons"]
    loops = [
        [Vector((x / 10, y / 10, 0)) for x, y in loop]
        for loop in [polygon["hull_um"]] + polygon["holes_um"]
    ]
    pts = [p for loop in loops for p in loop]
    tris = geometry.tessellate_polygon(loops)
    area2 = sum(geometry.area_tri(pts[i], pts[j], pts[k]) for i, j, k in tris) * 100
    assert abs(area2 - polygon["area_um2"]) < 0.05, (key, area2, polygon["area_um2"])
    print("Checked cap area", key, area2)
    n = len(pts)
    h = part["display_thickness_um"] / 10
    verts = [(p.x, p.y, z) for z in (0, h) for p in pts]
    faces = list(tris) + [tuple(k + n for k in t[::-1]) for t in tris]
    start = 0
    for loop in loops:
        for i in range(len(loop)):
            a, b = start + i, start + (i + 1) % len(loop)
            faces.append((a, b, b + n, a + n))
        start += len(loop)
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges), key
    assert abs(bm.calc_volume() - area2 * h / 100) < 0.003
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(layer + " | " + key, mesh)
    scene.collection.objects.link(obj)
    obj["source_layer"] = layer
    obj["top_cell"] = audit["selected_cell"]
    obj["schematic_z"] = True
    col, met, rough = palette[key]
    mat = bpy.data.materials.new(part["material"])
    mat.use_nodes = True
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Metallic"].default_value = met
    bs.inputs["Roughness"].default_value = rough
    mat.diffuse_color = (*col, 1)
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Edge highlights", "BEVEL")
    bevel.width = {"substrate": 0.082, "trace": 0.026, "beam": 0.035}.get(key, 0.038)
    bevel.segments = 3
    bevel.harden_normals = True
    return obj


objects = {p["id"]: make(p) for p in plan["parts"]}
scene.frame_start = 1
scene.frame_end = 5
for i in range(1, 6):
    exp = i == 5
    state = states["states"][2 if exp else i - 1]
    scene.timeline_markers.new("Exploded • before release" if exp else state["title"], frame=i)
    for p in plan["parts"]:
        k = p["id"]
        obj = objects[k]
        obj.hide_render = obj.hide_viewport = k not in state["present"]
        obj.location.z = p["display_z_um"] / 10 + (
            {"substrate": 0, "anchor": 3.3, "spacer": 3.3, "beam": 6.6, "trace": 10}[k]
            if exp
            else 0
        )
        for field in ["hide_render", "hide_viewport", "location"]:
            obj.keyframe_insert(data_path=field, frame=i)
    center = 5.5 if exp else 0.4
    view.location = (22, -46, (26 if exp else 31) + center)
    point(view, (0, 0, center))
    view.keyframe_insert(data_path="location", frame=i)
    view.keyframe_insert(data_path="rotation_euler", frame=i)
    cam.ortho_scale = 41.5 if exp else 29.6
    cam.keyframe_insert(data_path="ortho_scale", frame=i)
scene.frame_set(4)
for screen in bpy.data.screens:
    for area_item in screen.areas:
        if area_item.type == "VIEW_3D":
            sp = area_item.spaces.active
            sp.region_3d.view_perspective = "CAMERA"
            sp.overlay.show_overlays = False
            sp.shading.color_type = "MATERIAL"
scene.render.filepath = "//step-"
bpy.ops.wm.save_as_mainfile(filepath=str(root / "cantilever.blend"), compress=True)
for i in [5, 4, 3, 2, 1]:
    scene.frame_set(i)
    scene.render.filepath = str(root / f"step-{i:02}.png")
    bpy.ops.render.render(write_still=True)

# Keep the label template associated with this exact geometry.
copyfile(Path(__file__).with_name("overview.svg"), root / "overview.svg")
