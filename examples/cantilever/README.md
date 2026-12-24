# From a five-layer GDSII layout to a released MEMS cantilever

[Project home](../../README.md) · [中文海报](poster.zh-CN.png) · [Standalone ZIP (7.83 MB)](https://github.com/czechiuu/gds-process-3d/releases/download/mems-cantilever-v1/MEMS-Cantilever.zip) · [Repository ZIP](https://github.com/czechiuu/gds-process-3d/archive/refs/heads/main.zip)

![Four process views showing the permanent anchor, sacrificial spacer, perforated beam and gold trace](overview.png)

**Quick start.** Extract the standalone ZIP and open `overview.png`. Its GDS, Blender project and SVG are under `output/`. The links below point to the same files in the repository.

Watch the space beneath the perforated paddle in steps 3 and 4. The orange spacer disappears, while the left anchor stays in place. The illustrated beam is flat after release. All dimensions are synthetic, heights are exaggerated and no mechanical deformation is simulated.

## Explore the files

- **KLayout.** Open [cantilever.gds](cantilever.gds) and select `MEMS_CANTILEVER`. Compare it with the [2D layout](layout.svg). The paddle contains five columns of four holes.
- **Blender.** In [cantilever.blend](cantilever.blend), select frames 1–4 on the timeline. Frame 5 separates the layers of frame 3 to show the stack before release. Each layer is an editable mesh. One scene unit represents 10 µm.
- **Inkscape.** Extract the repository ZIP before opening [overview.svg](overview.svg). Keep the four linked PNGs beside it. Text and arrows are vector objects. To change the 3D geometry, edit the Blender model and render again.
- **Process record.** Compare the explicit [record](process_plan.json) with the validated [list of visible parts](process_states.json). The renderer checks the GDS digest, selected cell and the area of each triangulated face against the layout audit.

| Layer / datatype | Region | First visible | Removed |
| --- | --- | --- | --- |
| 1/0 | Substrate | Initial | Retained |
| 2/0 | Permanent anchor | Step 1 | Retained |
| 3/0 | Sacrificial spacer | Step 1 | Step 4 |
| 4/0 | Perforated beam | Step 2 | Retained |
| 5/0 | Gold trace and pads | Step 3 | Retained |

<details>
<summary>Exploded view before release</summary>

![Gold trace, beam, anchor and spacer separated above the substrate](step-05.png)

</details>

## Rebuild from the repository root

Use Python 3.12 in a virtual environment and Blender 4.3.2 on your path. This example uses the standalone KLayout Python package. The original [assembly demo](../../references/synthetic-example.md) uses the KLayout application.

```sh
python -m pip install klayout==0.30.12
python examples/cantilever/prepare.py build/cantilever
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python examples/cantilever/render.py -- build/cantilever
```

[prepare.py](prepare.py) creates a new folder, generates the synthetic GDS, reads it back and checks the 20 holes and four states. Stop there for a geometry-only run. [render.py](render.py) writes the editable model, five PNGs and the linked SVG overview. Append `--draft` after the output folder for a faster preview. Use a fresh directory for every run. GDS timestamps may vary, so each run records the hash of its own file.

The masks and process plan here describe this example only. For a different device, provide its layer map and process history to the [skill](../../SKILL.md).
