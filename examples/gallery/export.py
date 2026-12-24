"""Build an editable static gallery scene and GLB with Blender in background mode."""

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector, geometry

# Working at this scale keeps Blender's geometry operations away from tiny values.
SCALE = 0.01  # Blender units per micrometre
ELEVATIONS = {
    "cantilever": 34,
    "gears": 41,
    "comb": 39,
    "ring": 39.5,
    "spiral": 40,
    "flex": 40,
    "mixer": 40,
    "mirror": 39,
    "flip": 27,
}
PALETTE = {
    "graphite": "3C4B5D",
    "navy": "365571",
    "teal": "3B8B98",
    "gold": "D5A668",
    "aqua": "68B5BA",
    "copper": "BE7854",
    "silver": "ADC1D3",
    "blue": "557FAD",
    "violet": "916EB4",
    "amber": "CA7C49",
}


def pigment(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    def linear(i):
        value = int(PALETTE[name][i : i + 2], 16) / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    mat.diffuse_color = tuple(linear(i) for i in (0, 2, 4)) + (1.0,)
    mat.metallic = {"gold": 0.78, "copper": 0.72, "graphite": 0.52, "silver": 0.76}.get(
        name, 0.31
    )
    mat.roughness = 0.26 if mat.metallic >= 0.7 else 0.34
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = mat.metallic
    shader.inputs["Roughness"].default_value = mat.roughness
    return mat


def area(ring):
    x, y = np.asarray(ring, float).T
    return abs(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))) / 2


def contains(ring, centers):
    """Test triangle centroids by ray crossing. The CDT respects every ring edge."""
    x, y = centers.T
    inside = np.zeros(len(x), dtype=bool)
    a, b = ring[-1]
    for c, d in ring:
        if b != d:
            inside ^= ((b > y) != (d > y)) & (x < a + (c - a) * (y - b) / (d - b))
        a, b = c, d
    return inside


def triangulate(rings):
    """Keep triangles inside the outer boundary and outside every hole."""
    expected = area(rings[0]) - sum(map(area, rings[1:]))
    if not math.isfinite(expected) or expected <= 0:
        raise ValueError("Invalid polygon area")
    points, edges = [], []
    for ring in rings:
        offset = len(points)
        points.extend(map(Vector, ring))
        edges.extend(
            (offset + i, offset + (i + 1) % len(ring)) for i in range(len(ring))
        )
    verts, _, faces, *_ = geometry.delaunay_2d_cdt(points, edges, [], 1, 1e-6, False)
    xy = np.asarray(verts, float)
    triangles = np.asarray(faces, int)
    centers = xy[triangles].mean(axis=1)
    keep = contains(rings[0], centers)
    for hole in rings[1:]:
        keep &= ~contains(hole, centers)
    triangles = triangles[keep]
    a, b, c = xy[triangles].transpose(1, 0, 2)
    twice = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (
        b[:, 1] - a[:, 1]
    )
    if not math.isclose(abs(twice).sum() / 2, expected, rel_tol=1e-5, abs_tol=0.001):
        raise ValueError("Triangulation changed the polygon area")
    triangles[twice < 0] = triangles[twice < 0, ::-1]
    # Shared edges cancel. The remainder includes both outer and hole walls.
    boundary = set()
    for tri in triangles.tolist():
        for start, end in zip(tri, tri[1:] + tri[:1]):
            if (end, start) in boundary:
                boundary.remove((end, start))
            else:
                boundary.add((start, end))
    return xy, triangles.tolist(), boundary, expected


def measure(mesh):
    tmp = bmesh.new()
    try:
        tmp.from_mesh(mesh)
        valid = all(e.is_manifold and e.is_contiguous for e in tmp.edges)
        return (
            valid,
            tmp.calc_volume(signed=True) / SCALE**3,
            min(f.calc_area() for f in tmp.faces),
        )
    finally:
        tmp.free()


def build_part(part, collection):
    name, z0, z1 = part["name"], part["z0"], part["z1"]
    if not math.isfinite(z1 - z0) or z1 <= z0:
        raise ValueError(f"Invalid height for {name}")
    verts, faces = [], []
    total, holes = 0, 0
    for polygon in part["polys"]:
        points, triangles, boundary, footprint = triangulate(polygon)
        start, n = len(verts), len(points)
        holes += len(polygon) - 1
        total += footprint
        verts.extend(
            (x * SCALE, y * SCALE, z * SCALE) for z in (z0, z1) for x, y in points
        )
        faces.extend([start + i for i in reversed(tri)] for tri in triangles)
        faces.extend([start + n + i for i in tri] for tri in triangles)
        faces.extend(
            (start + a, start + b, start + b + n, start + a + n) for a, b in boundary
        )

    expected = total * (z1 - z0)
    origin = (np.min(verts, axis=0) + np.max(verts, axis=0)) / 2
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata((np.asarray(verts) - origin).tolist(), [], faces)
    mesh.update()
    valid, volume, _ = measure(mesh)
    if not valid or not math.isclose(volume, expected, rel_tol=1e-4):
        raise ValueError(f"Invalid extrusion for {name}")
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = tuple(origin)
    mesh.materials.append(pigment(part["material"]))
    obj["z_min_um"], obj["z_max_um"] = float(z0), float(z1)
    obj["planar_area_um2"], obj["through_holes"] = float(total), holes
    obj["schematic"] = True

    # A small, reversible bevel softens highlights. Fall back to the audited mesh
    # if the modifier would leave damaged faces or alter volume by more than 2%.
    bevel = obj.modifiers.new("Edge highlights", "BEVEL")
    bevel.width = min(0.30, (z1 - z0) * 0.11) * SCALE
    bevel.segments = 3
    bevel.use_clamp_overlap = bevel.harden_normals = True
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(36)
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    ok, rounded, face = measure(evaluated.data)
    if not ok or not math.isclose(rounded, expected, rel_tol=0.02) or face < 1e-13:
        obj.modifiers.remove(bevel)
    return obj


def studio(scene, objects, elevation):
    lights = bpy.data.collections.new("Studio")
    scene.collection.children.link(lights)
    corners = [Vector(p) + obj.location for obj in objects for p in obj.bound_box]
    pivot = Vector((np.min(corners, axis=0) + np.max(corners, axis=0)) / 2)
    el = math.radians(elevation - 0.6)
    az = math.atan(0.173 / math.sin(el))
    eye = Vector(
        (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))
    ).normalized()
    rotation = (-eye).to_track_quat("-Z", "Y")
    projected = [rotation.inverted() @ (p - pivot) for p in corners]
    camera = bpy.data.cameras.new("Oblique")
    camera.type = "ORTHO"
    camera.ortho_scale = max(max(abs(p.x), abs(p.y) * 1.6) for p in projected) * 2.22
    obj = bpy.data.objects.new("Oblique", camera)
    lights.objects.link(obj)
    obj.location = pivot + eye * 6
    obj.rotation_euler = rotation.to_euler()
    scene.camera = obj
    for label, pos, energy, size, color in [
        ("Key", (-2, -3, 4), 380, 3, (1, 0.96, 0.9)),
        ("Fill", (3, -0.5, 2), 145, 2, (0.75, 0.85, 1)),
        ("Rim", (0.4, 3, 3), 300, 2, (0.86, 0.95, 1)),
    ]:
        light = bpy.data.lights.new(label, "AREA")
        light.energy, light.shape, light.size, light.color = energy, "DISK", size, color
        obj = bpy.data.objects.new(label, light)
        lights.objects.link(obj)
        obj.location = pos
        obj.rotation_euler = (pivot - obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.world = bpy.data.worlds.new("Neutral studio")
    scene.world.color = (0.22, 0.24, 0.28)
    scene.render.filepath = "//render/"
    scene.render.film_transparent = True
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1200
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.0001
    scene.unit_settings.length_unit = "MICROMETERS"
    for screen in bpy.data.screens:
        for region in screen.areas:
            space = region.spaces.active
            if region.type == "FILE_BROWSER" and space.params:
                space.params.directory = b"//"
            if region.type == "VIEW_3D":
                view = space.region_3d
                view.view_rotation, view.view_location = rotation, pivot
                view.view_distance, view.view_perspective = (
                    camera.ortho_scale * 0.79,
                    "ORTHO",
                )
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                space.shading.show_cavity = True
                space.clip_start = 0.001


def export(folder):
    states = json.loads((folder / "process_states.json").read_text(encoding="utf-8"))
    parts = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    name = states["source"]["cell"].lower().removeprefix("mems_")
    if name not in ELEVATIONS or states["status"] != "ready_for_preview":
        raise ValueError("Expected a prepared gallery example")
    expected = set(states["initial_present"])
    for step in states["states"]:
        expected.update(step["added"])
    if (
        not expected
        or expected != {p["name"] for p in parts}
        or len(expected) != len(parts)
    ):
        raise ValueError("Geometry does not match the process states")
    targets = [folder / (name + suffix) for suffix in (".blend", ".glb")]
    for dest in targets:
        if dest.exists() or dest.is_symlink():
            raise FileExistsError(f"Output already exists: {dest}")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = name + " | schematic"
    scene["units_note"] = (
        "1 Blender unit = 100 micrometres. Heights and widths are illustrative."
    )
    body = bpy.data.collections.new("Device")
    scene.collection.children.link(body)
    objects = [build_part(part, body) for part in parts]
    bpy.context.view_layer.update()
    studio(scene, objects, ELEVATIONS[name])
    # Blender operators can replace files, so stage in a fresh directory, then
    # create final files exclusively. Never open an existing output for writing.
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        blend, glb = [Path(tmp) / p.name for p in targets]
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True, copy=True)
        bpy.ops.export_scene.gltf(
            filepath=str(glb),
            export_format="GLB",
            export_apply=True,
            export_animations=False,
            export_extras=True,
            export_cameras=False,
            export_lights=False,
        )
        if not all(p.is_file() and p.stat().st_size for p in (blend, glb)):
            raise RuntimeError("Blender export failed")
        for src, dest in zip((blend, glb), targets):
            with src.open("rb") as data, dest.open("xb") as out:
                shutil.copyfileobj(data, out)
    print(f"Exported {name} with {len(parts)} parts to {folder}")


if __name__ == "__main__":
    if (
        not bpy.app.background
        or bpy.data.filepath
        or "--" not in sys.argv
        or len(sys.argv) - sys.argv.index("--") != 2
    ):
        raise RuntimeError(
            "Use a fresh Blender background session with -- <prepared-directory>"
        )
    export(Path(sys.argv[-1]).resolve(strict=True))
