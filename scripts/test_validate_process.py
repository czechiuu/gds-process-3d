"""Behavior tests for cumulative fabrication states; run with Python's unittest."""
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest

from validate_process import main, validate_process


def example():
    def part(name, kind, layer=None):
        origin = {"kind": kind}
        if layer is not None:
            origin["layer_key"] = layer
        return {"id": name, "material": name, "source": origin,
                "physical_thickness_um": None, "display_thickness_um": 2,
                "display_z_um": 0, "evidence": "Synthetic test fixture; not a process recipe",
                "status": "schematic"}
    def step(name, phase, add=(), remove=()):
        return {"id": name, "title": name, "phase": phase,
                "add": list(add), "remove": list(remove),
                "evidence": "Synthetic explicit order", "status": "schematic"}
    return {"schema_version": 1, "source": {"gds_sha256": "a" * 64, "cell": "test"},
            "parts": [part("base", "schematic"), part("marker", "gds", "61/7"),
                      part("frame", "gds", "61/4"), part("guide", "cad")],
            "initial_present": ["base"],
            "steps": [step("mark", "fabrication", ["marker"]),
                      step("border", "fabrication", ["frame"]),
                      step("fit", "assembly", ["guide"]),
                      step("release", "release", remove=["marker"]),
                      step("observe", "operation")]}


class ProcessTests(unittest.TestCase):
    def test_cumulative_release_keeps_guide_and_operation_adds_nothing(self):
        data = example()
        untouched = copy.deepcopy(data)
        result = validate_process(data)
        self.assertEqual(data, untouched)
        self.assertEqual([s["id"] for s in result["states"]], [s["id"] for s in data["steps"]])
        self.assertEqual(result["states"][2]["present"], ["base", "marker", "frame", "guide"])
        self.assertEqual(result["states"][3]["present"], ["base", "frame", "guide"])
        self.assertEqual(result["states"][4]["present"], result["states"][3]["present"])
        self.assertEqual(result["states"][4]["phase"], "operation")
        self.assertEqual(result["status"], "ready_for_preview")

    def test_add_existing_part_rejected(self):
        data = example()
        data["steps"][1]["add"].append("marker")
        with self.assertRaisesRegex(ValueError, "already present"):
            validate_process(data)

    def test_remove_absent_part_rejected(self):
        data = example()
        data["steps"][0]["remove"] = ["guide"]
        with self.assertRaisesRegex(ValueError, "not present"):
            validate_process(data)

    def test_unknown_reference_rejected(self):
        data = example()
        data["steps"][0]["add"] = ["invented"]
        with self.assertRaisesRegex(ValueError, "unknown part"):
            validate_process(data)

    def test_pending_is_explicit_and_does_not_prevent_preview_state(self):
        data = example()
        data["parts"][2].update(status="pending", evidence="Layer material not supplied")
        data["steps"][3].update(status="pending", evidence="Release order not supplied")
        result = validate_process(data)
        self.assertEqual(result["status"], "requires_confirmation")
        self.assertEqual([(p["kind"], p["id"]) for p in result["pending"]],
                         [("part", "frame"), ("step", "release")])
        self.assertEqual(len(result["states"]), 5)
        self.assertEqual(result["states"][3]["status"], "pending")

    def test_duplicate_ids_rejected(self):
        for target in ("parts", "steps", "initial_present"):
            with self.subTest(target=target):
                data = example()
                data[target].append(copy.deepcopy(data[target][0]))
                with self.assertRaisesRegex(ValueError, "duplicate"):
                    validate_process(data)

    def test_nonfinite_negative_and_boolean_dimensions_rejected(self):
        for field, value in [("physical_thickness_um", -1), ("physical_thickness_um", 0),
                             ("display_thickness_um", 0), ("display_thickness_um", float("nan")),
                             ("display_z_um", float("inf")), ("display_z_um", True)]:
            with self.subTest(field=field, value=value):
                data = example()
                data["parts"][0][field] = value
                with self.assertRaises(ValueError):
                    validate_process(data)

    def test_gds_requires_layer_datatype_and_non_gds_does_not_use_it(self):
        data = example()
        del data["parts"][1]["source"]["layer_key"]
        with self.assertRaisesRegex(ValueError, "layer/datatype"):
            validate_process(data)
        data = example()
        data["parts"][0]["source"]["layer_key"] = "61/7"
        with self.assertRaisesRegex(ValueError, "only applies to GDS"):
            validate_process(data)

    def test_unknown_phase_missing_evidence_and_conflicting_delta_rejected(self):
        for change in ({"phase": "automatic"}, {"evidence": " "}, {"remove": ["marker"]}):
            with self.subTest(change=change):
                data = example()
                data["steps"][0].update(change)
                with self.assertRaises(ValueError):
                    validate_process(data)

    def test_cli_writes_once_and_never_overwrites_input_or_output(self):
        with tempfile.TemporaryDirectory(prefix="process-states-test-", dir=Path.cwd()) as directory:
            self.assertEqual(Path(directory).resolve().parent, Path.cwd().resolve())
            source = Path(directory) / "process.json"
            output = Path(directory) / "states.json"
            source.write_text(json.dumps(example()), encoding="utf-8")
            original = source.read_bytes()
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(source), "--output", str(output)]), 0)
            rendered = output.read_bytes()
            self.assertEqual(json.loads(rendered)["states"][-1]["phase"], "operation")
            for destination in (output, source):
                with self.subTest(destination=destination.name):
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                        main([str(source), "--output", str(destination)])
                    self.assertEqual(error.exception.code, 2)
            self.assertEqual(output.read_bytes(), rendered)
            self.assertEqual(source.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
