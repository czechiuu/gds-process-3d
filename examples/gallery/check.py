"""Check the synthetic gallery with Python 3.10+ and the KLayout Python package."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from inspect_gds import inspect
from validate_process import validate_process


def check(path):
    """Bind the visualization plan to its layout and check the visible parts."""
    plan = json.loads(path.with_name("process_plan.json").read_text(encoding="utf-8"))
    states = validate_process(plan)
    audit = inspect(path, plan["source"]["cell"])
    if audit["source_sha256"] != plan["source"]["gds_sha256"]:
        raise ValueError(f"{path.name}: layout differs from the plan's source")
    keys = [part["source"]["layer_key"] for part in plan["parts"]]
    if set(keys) != set(audit["layers"]):
        raise ValueError(f"{path.name}: expected and inspected layers differ")
    for key, layer in audit["layers"].items():
        if not layer["polygon_count"] or layer["area_um2"] <= 0:
            raise ValueError(f"{path.name}: empty layer {key}")
    if states["status"] != "ready_for_preview":
        raise ValueError(f"{path.name}: unresolved process steps")
    final = set(states["states"][-1]["present"])
    expected = {part["id"] for part in plan["parts"]}
    if path.stem == "cantilever":
        if audit["layers"]["4/0"]["hole_count"] != 20:
            raise ValueError("Expected 20 holes in the cantilever beam")
        expected.remove("spacer")
    if final != expected:
        raise ValueError(f"{path.name}: unexpected parts in the final view")
    holes = sum(layer["hole_count"] for layer in audit["layers"].values())
    print(
        f"{path.stem:12}  {len(keys):2} parts   {holes:2} holes   {len(final):2} visible at end"
    )


if __name__ == "__main__":
    check(HERE.parent / "cantilever" / "cantilever.gds")
    for name in ("gears", "comb", "ring", "spiral", "flex", "mixer", "mirror", "flip"):
        check(HERE / name / f"{name}.gds")
