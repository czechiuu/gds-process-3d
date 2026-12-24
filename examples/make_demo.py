"""KLayout batch macro. Generate a wholly synthetic registration fixture."""
import importlib.util
import json
import math
from pathlib import Path

import pya

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("inspector", root / "scripts" / "inspect_gds.py")
inspector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inspector)
target = Path(globals()["demo_dir"]).resolve(strict=True)
source = target / "fixture.gds"
if source.exists():
    raise FileExistsError(source)
layout = pya.Layout()
layout.dbu = 0.01
top = layout.create_cell("REGISTRATION_FIXTURE")


def point(x, y):
    return pya.Point(round(x / layout.dbu), round(y / layout.dbu))


def disc(r, x=0, y=0):
    angles = [2 * math.pi * i / 96 for i in range(96)]
    return pya.Region(pya.Polygon([point(x + r * math.cos(t), y + r * math.sin(t)) for t in angles]))


def plate(x, y, corner):
    outline = [(-x + corner, -y), (x - corner, -y), (x, -y + corner), (x, y - corner),
               (x - corner, y), (-x + corner, y), (-x, y - corner), (-x, -y + corner)]
    return pya.Region(pya.Polygon([point(*xy) for xy in outline]))


frame = plate(57, 44, 8) - disc(22)
for x in (-43, 43):
    for y in (-30, 30):
        frame -= disc(5, x, y)
features = [
    ("base", (70, 3), plate(66, 53, 9), 0, 7),
    ("marker", (61, 7), disc(16), 7, 27),
    ("frame", (61, 4), frame, 7, 10),
    ("guide", (85, 1), disc(32) - disc(22), 17, 8),
]
for key, layer, region, z, height in features:
    top.shapes(layout.layer(*layer)).insert(region)
layout.write(str(source))
audit = inspector.export(source, target / "audit.json")
if audit["status"] != "ready" or audit["selected_cell"] != top.name:
    raise ValueError("Unexpected synthetic layout")
if audit["layers"]["61/4"]["hole_count"] != 5 or audit["layers"]["85/1"]["hole_count"] != 1:
    raise ValueError("A through-hole was lost in the GDS round trip")

parts = []
for name, layer, _, z, height in features:
    parts.append(dict(id=name, material="illustrative finish for " + name,
                      source=dict(kind="gds", layer_key="%s/%s" % layer),
                      physical_thickness_um=None, display_z_um=z, display_thickness_um=height,
                      status="schematic", evidence="Synthetic fixture geometry"))


def stage(key, title, phase, add=(), remove=()):
    return dict(id=key, title=title, phase=phase, add=list(add), remove=list(remove),
                status="schematic", evidence="Explicit demonstration sequence")


plan = dict(schema_version=1,
            source=dict(cell=audit["selected_cell"], gds_sha256=audit["source_sha256"]),
            parts=parts, initial_present=["base"], steps=[
                stage("mark", "Place locator", "fabrication", ["marker"]),
                stage("border", "Form frame", "fabrication", ["frame"]),
                stage("fit", "Fit guide ring", "assembly", ["guide"]),
                stage("release", "Remove locator", "release", remove=["marker"]),
            ])
with (target / "process_plan.json").open("x", encoding="utf-8") as out:
    json.dump(plan, out, indent=2, allow_nan=False)
    out.write("\n")
