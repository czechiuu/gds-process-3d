"""Read a gallery layout with the KLayout Python package and stage its geometry."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLES = (
    "cantilever",
    "gears",
    "comb",
    "ring",
    "spiral",
    "flex",
    "mixer",
    "mirror",
    "flip",
)
# The cantilever plan uses physical descriptions. The other examples use palette names.
COLORS = {
    "substrate": "graphite",
    "anchor": "navy",
    "spacer": "amber",
    "beam": "teal",
    "trace": "gold",
}


def ring(points):
    """Convert KLayout's winding to CCW exteriors and CW holes, in micrometres."""
    if len(points) < 3:
        raise ValueError("Expected a polygon ring")
    return [[round(x, 4), round(y, 4)] for x, y in [points[0], *points[:0:-1]]]


def prepare(name, output):
    sys.path.insert(0, str(HERE.parents[1] / "scripts"))
    from inspect_gds import inspect
    from validate_process import validate_process

    folder = (HERE.parent if name == "cantilever" else HERE) / name
    plan = json.loads((folder / "process_plan.json").read_text(encoding="utf-8"))
    states = validate_process(plan)
    if states["status"] != "ready_for_preview":
        raise ValueError("The example plan has unresolved steps")
    audit = inspect(folder / f"{name}.gds", plan["source"]["cell"])
    if audit["source_sha256"] != plan["source"]["gds_sha256"]:
        raise ValueError("Layout and plan refer to different GDS files")
    if audit["dbu_um"] != 0.001:
        raise ValueError("Expected the gallery's 1 nm layout grid")
    keys = [p["source"]["layer_key"] for p in plan["parts"]]
    if len(keys) != len(set(keys)) or set(keys) != set(audit["layers"]):
        raise ValueError("The gallery uses one part per layer/datatype pair")

    geometry = []
    for part, key in zip(plan["parts"], keys):
        layer = audit["layers"][key]
        if layer["area_um2"] <= 0 or layer["texts"]:
            raise ValueError(
                f"Expected a non-empty polygon layer without text at {key}"
            )
        shapes = [
            [ring(p["hull_um"]), *map(ring, p["holes_um"])] for p in layer["polygons"]
        ]
        z = part["display_z_um"]
        material = COLORS[part["id"]] if name == "cantilever" else part["material"]
        geometry.append(
            {
                "name": part["id"],
                "material": material,
                "z0": z,
                "z1": z + part["display_thickness_um"],
                "polys": shapes,
                "layer": key,
            }
        )

    output.mkdir(parents=True, exist_ok=False)
    for filename, data in (
        ("geometry.json", geometry),
        ("process_states.json", states),
    ):
        with (output / filename).open("x", encoding="utf-8") as f:
            json.dump(data, f, allow_nan=False)
    print(f"Prepared {len(geometry)} parts in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("example", choices=EXAMPLES)
    parser.add_argument("output", type=Path, help="New directory for this example")
    args = parser.parse_args()
    try:
        prepare(args.example, args.output)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"Cannot prepare {args.example}: {exc}\n")
