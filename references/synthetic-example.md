# Synthetic example · a removable locator

The demonstration uses a computer-generated plate, an orange locator, a frame with five through-holes and a guide ring. All dimensions, layer keys, finishes and operations belong to the illustration. They carry no fabrication recommendation.

## Run the example

From the repository root, choose a fresh output directory. The command launches local KLayout and Blender processes. Each run creates its own synthetic input.

```sh
python scripts/check_environment.py
python examples/run_demo.py --output demo-output
```

To inspect the geometry and state files without rendering, use a separate directory.

```sh
python examples/run_demo.py --no-render --output demo-output-audit
```

[make_demo.py](../examples/make_demo.py) writes a synthetic GDS, reads it back through the inspector and builds a manifest using the actual file digest. [run_demo.py](../examples/run_demo.py) invokes the state validator and checks membership. [render_demo.py](../examples/render_demo.py) builds the four scenes in Blender, checks cap areas and renders the sequence.

## Follow the geometry

The initial state has one base. Layer keys are assigned explicitly. The locator and frame use different datatypes of the same GDS layer. Each retains its own shape and lifecycle.

| Step | Change | Parts visible at the end |
| --- | --- | --- |
| 01 | Place the locator on the base | base, marker |
| 02 | Add the frame around the locator | base, marker, frame |
| 03 | Seat the ring on the frame | base, marker, frame, guide |
| 04 | Remove the locator only | base, frame, guide |

Verify five holes in the frame and one in the ring. In the last frame the base should be visible through the central opening. The four corner holes retain their positions throughout. The demonstration uses a display thickness for each part and leaves physical thickness unknown.

## Inspect the outputs

| File | Purpose |
| --- | --- |
| `fixture.gds`, `audit.json` | Generated layout and measured 2D geometry |
| `process_plan.json`, `process_states.json` | Explicit inputs and cumulative states |
| `fixture.blend` | Four scenes that share the same underlying parts |
| `step-01.png` through `step-04.png` | Individual renders without baked-in labels |
| `overview.svg` | Editable labels and arrows linking the four PNGs by relative path |

Keep the SVG and its PNGs together. The Blender scene uses 10 µm per scene unit. The removable bevel modifier highlights edges for presentation. Area checks use the original mesh before applying that effect.

## Independent small tests

The [geometry test](../scripts/test_inspect_gds.py) also constructs a smaller square-window example at 0.002 µm per database unit. A 100 × 80 rectangle with a 20 × 20 hole has a net area of 0.0304 µm². The square in the other datatype has an area of 0.0004 µm². The [state tests](../scripts/test_validate_process.py) separately exercise invalid inputs, uncertainty, removals and an operating step with unchanged membership.

For a real layout, collect the actual layer map and process record. Follow the [file contracts](contracts.md) and adapt the model to the design. The example renderer accepts only its own synthetic fixture.
