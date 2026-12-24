"""Render only the bundled synthetic fixture, using Blender's background Python."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

target = Path(sys.argv[sys.argv.index("--") + 1]).resolve(strict=True)


def read(name):
    return json.loads((target / name).read_text(encoding="utf-8"))


audit = read("audit.json")
plan = read("process_plan.json")
states = read("process_states.json")
digest = hashlib.sha256((target / "fixture.gds").read_bytes()).hexdigest()
if (audit["status"] != "ready" or states["status"] != "ready_for_preview"
        or states["source"] != plan["source"]
        or plan["source"] != {"cell": audit["selected_cell"], "gds_sha256": digest}
        or audit["source_sha256"] != digest or audit["coordinate_unit"] != "um"):
    raise ValueError("Layout, plan and states do not describe the same fixture")
if len(states["states"]) != 4 or (target / "fixture.blend").exists():
    raise ValueError("Use a new output directory for the four-step demo")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.file_preview_type = "NONE"
scene0 = bpy.context.scene
SCALE = 0.1  # 1 Blender unit = 10 micrometers
finishes = {
    "base": ((.47, .57, .65), .40, .39),
    "marker": ((.98, .119, .024), .18, .35),
    "frame": ((.023, .205, .24), .51, .29),
    "guide": ((.91, .48, .125), .72, .23),
}


def material(name):
    color, metal, rough = finishes[name]
    mat = bpy.data.materials.new(name + " / schematic")
    if mat.node_tree is None:
        mat.use_nodes = True
    mat.diffuse_color = (*color, 1)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    return mat


def make_part(part):
    name = part["id"]
    key = part["source"]["layer_key"]
    layer = audit["layers"][key]
    if layer["polygon_count"] != 1:
        raise ValueError("Expected one connected polygon per fixture part")
    polygon = layer["polygons"][0]
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "2D"
    curve.fill_mode = "BOTH"
    height = part["display_thickness_um"] * SCALE
    curve.extrude = height / 2
    for loop in [polygon["hull_um"], *polygon["holes_um"]]:
        spline = curve.splines.new("POLY")
        spline.points.add(len(loop) - 1)
        for pt, (x, y) in zip(spline.points, loop):
            pt.co = (x * SCALE, y * SCALE, 0, 1)
        spline.use_cyclic_u = True
    prototype = bpy.data.objects.new(name + "_profile", curve)
    scene0.collection.objects.link(prototype)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(prototype.evaluated_get(graph))
    bpy.data.objects.remove(prototype, do_unlink=True)
    bpy.data.curves.remove(curve)
    mesh.name = name
    top_area = sum(face.area for face in mesh.polygons if face.normal.z > .999) / SCALE**2
    if not math.isclose(top_area, polygon["area_um2"], rel_tol=2e-5):
        raise ValueError(f"{name}: cap area disagrees with GDS ({top_area})")
    obj = bpy.data.objects.new(name, mesh)
    obj.location.z = part["display_z_um"] * SCALE + height / 2
    obj["layer_datatype"] = key
    obj["source_cell"] = audit["selected_cell"]
    obj["hole_count"] = layer["hole_count"]
    obj["cap_area_um2"] = top_area
    obj["source_sha256"] = digest
    obj["display_thickness_um"] = part["display_thickness_um"]
    mesh.materials.append(material(name))
    # A removable edge highlight for the illustration. The source mesh stays intact.
    bevel = obj.modifiers.new("Display bevel", "BEVEL")
    bevel.width = .045
    bevel.segments = 3
    bevel.limit_method = "ANGLE"
    bevel.harden_normals = True
    return obj


parts = {item["id"]: make_part(item) for item in plan["parts"]}
world = bpy.data.worlds.new("Softbox")
if world.node_tree is None:
    world.use_nodes = True
world.node_tree.nodes.get("Background").inputs[0].default_value = (.75, .84, .97, 1)
world.node_tree.nodes.get("Background").inputs[1].default_value = .58


def aim(obj, position):
    obj.location = position
    obj.rotation_euler = (Vector((0, 0, 1.12)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


def light(name, xyz, size, power, color):
    data = bpy.data.lights.new(name, "AREA")
    data.size, data.energy, data.color = size, power, color
    return aim(bpy.data.objects.new(name, data), xyz)


camera = aim(bpy.data.objects.new("Camera", bpy.data.cameras.new("Comparison")), (10, -19, 19))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 18.6
shared = [camera,
          light("Key", (-9, -8, 20), 12, 4800, (1, .94, .84)),
          light("Fill", (14, -3, 10), 9, 1800, (.80, .92, 1)),
          light("Rim", (2, 14, 15), 8, 2400, (1, 1, 1))]
for i, state in enumerate(states["states"], 1):
    title = f"{i:02d} {state['title']}"
    scene = scene0 if i == 1 else bpy.data.scenes.new(title)
    scene.name = title
    scene.world, scene.camera = world, camera
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = .00001
    scene["step_id"] = state["id"]
    scene["source"] = "Synthetic fixture, illustrative thicknesses"
    for obj in shared + [parts[name] for name in state["present"]]:
        scene.collection.objects.link(obj)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x, scene.render.resolution_y = 720, 560
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.use_file_extension = True
    scene.render.use_overwrite = False
    scene.render.use_stamp = False
    for prop in scene.render.bl_rna.properties:
        if prop.identifier.startswith("use_stamp_") and prop.type == "BOOLEAN" and not prop.is_readonly:
            setattr(scene.render, prop.identifier, False)
    path = target / f"step-{i:02d}.png"
    if path.exists():
        raise FileExistsError(path)
    scene.render.filepath = str(path)
    bpy.ops.render.render(scene=scene.name, write_still=True)
    scene.render.filepath = "//" + path.name
bpy.ops.wm.save_as_mainfile(filepath=str(target / "fixture.blend"), relative_remap=False)
