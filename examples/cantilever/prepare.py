"""Create a fully synthetic MEMS example and pass it through the two repository tools."""

import hashlib
import json
import math
import sys
from pathlib import Path

import pya

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from inspect_gds import inspect
from validate_process import validate_process


def make_layout(path):
    layout = pya.Layout()
    layout.dbu = 0.001
    cell = layout.create_cell("MEMS_CANTILEVER")

    def pts(xys):
        return [pya.Point(round(x * 1000), round(y * 1000)) for x, y in xys]

    def region(xys):
        return pya.Region(pya.Polygon(pts(xys)))

    def box(x0, y0, x1, y1, d=0):
        return region(
            [
                (x0 + d, y0),
                (x0, y0 + d),
                (x0, y1 - d),
                (x0 + d, y1),
                (x1 - d, y1),
                (x1, y1 - d),
                (x1, y0 + d),
                (x1 - d, y0),
            ]
        )

    def deposit(num, area):
        area.merge()
        cell.shapes(layout.layer(num, 0)).insert(area)

    deposit(1, box(-120, -68, 120, 68, 2))
    anchor = box(-103, -48, -50, 48)
    sacrificial = box(-50, -48, 103, 48)
    deposit(2, anchor)
    deposit(3, sacrificial)
    device = box(-103, -48, -50, 48, 4) + box(-56, -18, 22, 18) + box(12, -43, 96, 43, 9)
    aperture = pya.Region()
    for x in [26, 40, 54, 68, 82]:
        for y in [-22.5, -7.5, 7.5, 22.5]:
            aperture += region(
                [
                    (x + 4.45 * math.cos(k * math.pi / 20), y + 4.45 * math.sin(k * math.pi / 20))
                    for k in range(40)
                ]
            )
    device -= aperture
    deposit(4, device)
    route = [
        (-76, 25),
        (-64, 25),
        (-49, 10),
        (13, 10),
        (18, 15),
        (18, 30),
        (24, 36),
        (84, 36),
        (90, 30),
    ]
    route += [
        (90, -30),
        (84, -36),
        (24, -36),
        (18, -30),
        (18, -15),
        (13, -10),
        (-49, -10),
        (-64, -25),
        (-76, -25),
    ]
    metal = (
        pya.Region(pya.Path(pts(route), 5400).polygon())
        + box(-94, -40, -61, -8, 3)
        + box(-94, 8, -61, 40, 3)
    )
    assert (metal - device).is_empty(), str(metal - device)[:500]
    assert (device - anchor - sacrificial).is_empty()
    deposit(5, metal)
    layout.write(str(path))


def main():
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=False, parents=True)
    source = out / "cantilever.gds"
    make_layout(source)
    audit = inspect(source)
    audit["source_path"] = source.name
    assert audit["source_sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
    assert audit["selected_cell"] == "MEMS_CANTILEVER"
    assert audit["layers"]["4/0"]["hole_count"] == 20
    specs = [
        ("substrate", "Si", 14, -14),
        ("anchor", "permanent support", 17, 0),
        ("spacer", "sacrificial film", 17, 0),
        ("beam", "structural film", 6, 17),
        ("trace", "Au", 2, 23),
    ]
    parts = [
        {
            "id": key,
            "material": material,
            "source": {"kind": "gds", "layer_key": f"{i}/0"},
            "physical_thickness_um": None,
            "display_thickness_um": h,
            "display_z_um": z,
            "status": "schematic",
            "evidence": "Synthetic retained regions and illustrative heights in prepare.py.",
        }
        for i, (key, material, h, z) in enumerate(specs, 1)
    ]
    assert {part["source"]["layer_key"] for part in parts} == set(audit["layers"])
    info = [
        ("Anchor and spacer", ["anchor", "spacer"], []),
        ("Form perforated beam", ["beam"], []),
        ("Pattern Au trace", ["trace"], []),
        ("Remove spacer", [], ["spacer"]),
    ]
    steps = [
        {
            "id": f"{i:02}",
            "title": name,
            "phase": "release" if rm else "fabrication",
            "add": add,
            "remove": rm,
            "status": "schematic",
            "evidence": "Illustrative sequence in prepare.py. Flat, zero-deflection depiction.",
        }
        for i, (name, add, rm) in enumerate(info, 1)
    ]
    plan = {
        "schema_version": 1,
        "source": {"gds_sha256": audit["source_sha256"], "cell": audit["selected_cell"]},
        "parts": parts,
        "initial_present": ["substrate"],
        "steps": steps,
    }
    states = validate_process(plan)
    assert states["states"][-1]["present"] == ["substrate", "anchor", "beam", "trace"]
    for name, data in [("audit", audit), ("process_plan", plan), ("process_states", states)]:
        (out / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    print("Layers / polygons / holes / area in um²")
    for k, v in audit["layers"].items():
        print(k, v["polygon_count"], v["hole_count"], v["area_um2"])
    print("States:", [v["present"] for v in states["states"]])


if __name__ == "__main__":
    main()
