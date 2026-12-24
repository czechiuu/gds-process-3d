# GDS to 3D — AI-assisted microfabrication process figures

[中文说明](README.zh-CN.md) · [MEMS example](examples/cantilever/) · [Download the standalone example (7.83 MB)](https://github.com/czechiuu/gds-process-3d/releases/download/mems-cantilever-v1/MEMS-Cantilever.zip) · [MIT](LICENSE)

Turn **GDSII layouts and process notes** into a sequence of 3D figures for a paper or presentation. This [Agent Skill](https://agentskills.io/specification) guides an assistant through geometry checks in KLayout, modeling in Blender and editable SVG labeling. Each step uses the same geometry and camera.

![GDSII layout beside four steps showing the anchor, perforated beam, gold trace and removal of the orange sacrificial layer](examples/GDS-Process.gif)

**Follow the orange layer.** In this synthetic MEMS cantilever, release removes the spacer. The anchor, gold trace and all 20 holes stay in place. Heights are exaggerated and the released beam is shown flat.

[Inspect the layout](examples/cantilever/layout.svg) · [Get the GDS](https://github.com/czechiuu/gds-process-3d/raw/refs/heads/main/examples/cantilever/cantilever.gds) · [Get the Blender model](https://github.com/czechiuu/gds-process-3d/raw/refs/heads/main/examples/cantilever/cantilever.blend) · [See the exploded view](examples/cantilever/step-05.png)

## Install the skill

With Node.js and the [Skills CLI](https://skills.sh/docs/cli), run this in your project directory and select your agent.

```sh
npx skills add czechiuu/gds-process-3d
```

This installs the instructions and example files. Install [KLayout](https://www.klayout.de/) and [Blender](https://www.blender.org/) separately to use the local rendering workflow. You can inspect the [finished figures](examples/cantilever/overview.png) without installing anything.

<details>
<summary>Manual installation for Codex, Claude Code and other clients</summary>

Choose **one** command from your project root.

```sh
# Codex
git clone https://github.com/czechiuu/gds-process-3d.git .agents/skills/gds-process-3d

# Claude Code
git clone https://github.com/czechiuu/gds-process-3d.git .claude/skills/gds-process-3d
```

For a ZIP download, extract the folder, rename it to `gds-process-3d` and place it in the appropriate skills directory. [SKILL.md](SKILL.md) should be directly inside that folder. [agents/openai.yaml](agents/openai.yaml) provides optional display and invocation settings.

[Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) · [Claude Code project skills](https://code.claude.com/docs/en/skills) · [Agent Skills format](https://agentskills.io/specification)

</details>

## Try it without a private layout

### MEMS cantilever

[Download the repository ZIP](https://github.com/czechiuu/gds-process-3d/archive/refs/heads/main.zip) and extract it. In [examples/cantilever](examples/cantilever/), open `cantilever.blend` and switch between frames **1–4** for the process or **5** for the exploded view. Edit the labels and arrows in `overview.svg` with Inkscape. Keep the four linked PNGs next to it.

[Rebuild this example](examples/cantilever/README.md) to see how the layer map, explicit process record and 3D model fit together.

### Assembly and removal

![Four matched views of a removable orange locator, perforated frame and guide ring](examples/preview.png)

The second example puts the locator and frame on different datatypes of the same GDS layer. Only the locator disappears in the final step. Run these commands from the skill root with Python 3.10+, KLayout with embedded Python and Blender.

```sh
python scripts/check_environment.py
python examples/run_demo.py --output demo-output
```

Open `demo-output/fixture.blend` or `demo-output/overview.svg`. To inspect geometry and process states without Blender, run `python examples/run_demo.py --no-render --output demo-output-audit`. Use a fresh directory on each run.

The environment check searches common installation folders and the system path. If an executable appears as `null`, set `KLAYOUT_BIN` or `BLENDER_BIN` to its full path. The check only locates programs. The demo exercises them.

## Use your own layout

Give your agent the GDS file, layer map and process notes. Try this prompt.

> Check my top cell, layer/datatype pairs and holes. Use my process notes to identify what stays and what is removed at each step. Flag missing information before modeling. Show a low-resolution preview from one camera, then deliver an editable Blender model, clean renders and SVG labels. List any exaggerated thicknesses.

| What you provide | What the assistant can produce |
| --- | --- |
| GDS alone | Candidate cells, geometry audit and an unordered layer preview |
| GDS and an explicit process plan | A list of parts present at each step, with uncertainties flagged |
| Confirmed layer mapping, geometry, process notes and an accessible 3D tool | A design-specific model, matched renders and editable labels |

**Why the notes matter.** GDS layer numbers alone cannot tell you which material a layer represents, its mask polarity or when it is removed. Both example renderers are specific to their layouts. The assistant builds a model for your design using an available local CLI or a connected CAD or Blender MCP tool.

## Reproduce and verify

- [Commands and JSON fields](references/contracts.md) for geometry inspection and process validation
- [Assembly walkthrough](references/synthetic-example.md) with expected states and checks
- [Modeling and rendering](references/model-and-render.md) for preserving holes, alignment and visibility

The assembly demo was tested on Windows with Python 3.13, KLayout 0.30.12 and Blender 5.2.1. The cantilever example was tested on Linux with Python 3.12, the KLayout 0.30.12 Python package and Blender 4.3.2. Agent hosts and MCP integrations have not been tested end to end.

Run the two test suites independently. Substitute your KLayout executable name if needed.

```sh
python scripts/test_validate_process.py
klayout -b -r scripts/test_inspect_gds.py
```

**Privacy.** The bundled geometry, validation and rendering scripts run locally. Audit files may contain paths, layout text and reconstructable geometry. Keep proprietary files out of public repositories and check how your agent handles data before sharing a design.

## Feedback and license

If you find a geometry problem, [open an issue](https://github.com/czechiuu/gds-process-3d/issues) with a synthetic example and your tool versions. If the skill helps you illustrate a process, a GitHub star is welcome.

[Lab website](https://www.microroboticsliu.com/) · [MIT License](LICENSE) · Copyright © 2026 czechiuu
