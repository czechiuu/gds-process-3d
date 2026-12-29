# GDS Process 3D

**[Intelligent Micro-Robot Lab · 课题组主页 ↗](https://www.microroboticsliu.com/)** · Shanghai Jiao Tong University

**Turn a GDSII layout into an editable 3D model.** Give your AI assistant a layout and a layer map. This [Agent Skill](SKILL.md) uses KLayout to check the geometry and Blender to build a model you can take apart, annotate and render.

[中文说明](README.zh-CN.md) · [Watch the 25-second demo](examples/gallery/demo.md) · [Explore the designs](examples/gallery/) · [MIT](LICENSE)

[![A cantilever stays in view as planar layouts become microgears, a comb drive, a ring resonator, an inductor, stretchable interconnects, a micromixer, a mirror and a flip chip](examples/gallery/layout-to-model.webp)](examples/gallery/demo.md)

**One skill, many designs.** Start with the [spiral inductor](examples/gallery/spiral/) to see how a lead passes beneath a coil. Open the [cantilever](examples/cantilever/) to see what remains when the orange spacer disappears.

## Try it

Install the skill in your project with [Node.js](https://nodejs.org/) and the [Skills CLI](https://skills.sh/docs/cli). Choose your agent when prompted.

```sh
npx skills add czechiuu/gds-process-3d
```

Install [KLayout](https://www.klayout.de/) and [Blender](https://www.blender.org/) separately for local modeling. Then give your agent this prompt.

> Use gds-process-3d on the bundled spiral inductor. Read spiral.gds and process_plan.json in examples/gallery/spiral. Trace the connection from the center via to the lower pad. Show the assembled and exploded views from the same angle, then save the editable Blender model.

[Browse the layout and layer map](examples/gallery/README.md) · [Open a finished Blender example](https://github.com/czechiuu/gds-process-3d/releases/download/mems-cantilever-v1/MEMS-Cantilever.zip)

<details>
<summary>Manual installation for Codex or Claude Code</summary>

Run the command for your agent from the project root.

```sh
# Codex
git clone https://github.com/czechiuu/gds-process-3d.git .agents/skills/gds-process-3d

# Claude Code
git clone https://github.com/czechiuu/gds-process-3d.git .claude/skills/gds-process-3d
```

For a [ZIP installation](https://github.com/czechiuu/gds-process-3d/archive/refs/heads/main.zip), extract and rename the folder to `gds-process-3d`, then place it under the corresponding skills directory. [SKILL.md](SKILL.md) belongs directly inside that folder.

[Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Claude Code skills](https://code.claude.com/docs/en/skills) · [Agent Skills specification](https://agentskills.io/specification)

</details>

## What can you see in 3D?

| Design | Look for |
| --- | --- |
| [Microgears](examples/gallery/gears/) · [Comb drive](examples/gallery/comb/) · [Micromirror](examples/gallery/mirror/) | Clearances between moving parts, interleaved fingers and the two hinge axes |
| [Ring resonator](examples/gallery/ring/) · [Spiral inductor](examples/gallery/spiral/) | Waveguide gaps and the crossover beneath a winding |
| [Micromixer](examples/gallery/mixer/) · [Stretchable interconnects](examples/gallery/flex/) · [Flip chip](examples/gallery/flip/) | Channel walls, serpentine bridges and copper pillars under the die |

The gallery uses synthetic layouts with illustrative heights and colors. The film shows the modeling sequence in animation. Each example has its own scale.

## Show a process step by step

![A perforated cantilever on a temporary orange spacer. The last view reveals the gap beneath the beam.](examples/GDS-Process.gif)

The same five layers tell a fabrication story. Open `output/cantilever.blend` in the [standalone example](https://github.com/czechiuu/gds-process-3d/releases/download/mems-cantilever-v1/MEMS-Cantilever.zip). Frames **1–4** show the process. Frame **5** separates the layers before release. All 20 beam holes stay open. Edit the labels in `output/overview.svg` with the linked PNGs beside it.

[Rebuild the cantilever](examples/cantilever/) · [Inspect its GDSII layout](examples/cantilever/layout.svg) · [See the exploded view](examples/cantilever/step-05.png)

## Bring your own layout

| If you have | Ask for |
| --- | --- |
| A GDSII file | Top cells, layer/datatype pairs, holes and a planar preview |
| A layer map with retained regions, materials, elevations and thicknesses | An editable model and an exploded view |
| Process notes describing additions and removals | Matched views of each step, clean renders and editable SVG labels |

Layer numbers alone do not specify mask polarity, material or process order. The agent checks missing information with you and adapts the geometry to your design. The examples illustrate geometry and process states. They do not predict performance or verify manufacturability.

**Keep private layouts local.** The bundled scripts run locally. Audit files can contain absolute paths, layout text and reconstructable geometry. Check your agent's data handling before sharing a design.

<details>
<summary>Reproduce the examples and run the checks</summary>

Use Python 3.10+, KLayout with embedded Python and Blender for the assembly demo. Its locator and frame use different datatypes on the same layer. Only the locator disappears.

```sh
python scripts/check_environment.py
python examples/run_demo.py --output demo-output
```

Open `demo-output/fixture.blend` or `demo-output/overview.svg`. Use a fresh output directory each time. For a geometry-only run, use `python examples/run_demo.py --no-render --output demo-output-audit`. If discovery returns `null`, set `KLAYOUT_BIN` or `BLENDER_BIN` to the executable path.

```sh
python scripts/test_validate_process.py
klayout -b -r scripts/test_inspect_gds.py
```

[Gallery checks](examples/gallery/) · [Commands and JSON fields](references/contracts.md) · [Assembly walkthrough](references/synthetic-example.md) · [Modeling and rendering](references/model-and-render.md)

The assembly demo was tested on Windows with Python 3.13, KLayout 0.30.12 and Blender 5.2.1. The cantilever and gallery were checked on Linux with Python 3.12, the KLayout 0.30.12 Python package and Blender 4.3.2. Agent hosts and MCP integrations have not been tested end to end.

</details>

[Report an issue with a synthetic layout](https://github.com/czechiuu/gds-process-3d/issues) · [Lab website](https://www.microroboticsliu.com/) · [MIT License](LICENSE) · © 2026 czechiuu
