# GDS 3D Process Figures

[https://www.microroboticsliu.com/](https://www.microroboticsliu.com/)

Turn a GDS layout and a documented process sequence into a set of 3D fabrication figures. This [Agent Skill](https://agentskills.io/specification) guides an assistant through geometry checks, assembly, release, rendering and editable labeling.

![Four rendered states showing an orange locator, a perforated frame, a guide ring and the open center after removal](examples/preview.png)

*Generated from a synthetic layout. The frame and ring stay in place when the orange locator is removed. All dimensions and finishes are illustrative.*

## Try it without a design file

Use Python 3.10 or later, [KLayout](https://www.klayout.de/) with embedded Python, and [Blender](https://www.blender.org/). Run these commands from the repository root.

```sh
python scripts/check_environment.py
python examples/run_demo.py --output demo-output
```

Open **`demo-output/fixture.blend`** to inspect the four scenes or **`demo-output/overview.svg`** to edit the labels and arrows. Keep the four PNGs next to the SVG. The demo also writes the generated GDS, its geometry audit, an explicit process plan and the cumulative part lists.

For a machine without Blender, run `python examples/run_demo.py --no-render --output demo-output-audit`. Choose a new output folder for each run.

The environment check looks on the system path and in common installation folders. A missing executable appears as `null`. Set `KLAYOUT_BIN` or `BLENDER_BIN` to the full executable path for a custom installation. The check only locates programs. The demo exercises them. Neither command installs dependencies.

## Install the skill

Clone this repository into the skill directory supported by your agent. If you downloaded a ZIP, extract the folder and rename it to `gds-process-3d` so that `SKILL.md` sits directly inside it.

| Host | Project directory | Documentation |
| --- | --- | --- |
| Codex | `.agents/skills/gds-process-3d/` | [Skill discovery](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code | `.claude/skills/gds-process-3d/` | [Project skills](https://code.claude.com/docs/en/skills) |
| Other Agent Skills clients | Use the client's documented skill directory | [Format specification](https://agentskills.io/specification) |

For example, run **one** of the following commands from your project root.

```sh
# Codex
git clone https://github.com/czechiuu/gds-process-3d.git .agents/skills/gds-process-3d

# Claude Code
git clone https://github.com/czechiuu/gds-process-3d.git .claude/skills/gds-process-3d
```

The optional `agents/openai.yaml` file provides display and invocation settings for OpenAI clients. The drawing instructions live in [SKILL.md](SKILL.md).

## Use your own layout

> Review my GDS and the attached process notes. Check the top cell, layer mapping and holes. Show a low-resolution process sequence before rendering the final figures. Keep labels editable and list any thickness exaggerations.

| Available inputs | What the agent can produce |
| --- | --- |
| GDS only | Cell candidates, a geometry audit and a layer preview without an assumed timeline |
| GDS and an explicit process plan | Step-by-step part membership and flagged uncertainties |
| Confirmed layer map, geometry, process notes and an accessible 3D tool | A design-specific model, matched views, clean renders and an editable labeling layer |

The agent can use a connected CAD or Blender MCP tool or an authorized local CLI. The included demo renderer is specific to the synthetic fixture. Custom layouts require a model built from their own geometry and records. GDS layer numbers alone do not reveal materials, mask polarity or process order.

### Read further

- [Commands and JSON fields](references/contracts.md) for geometry inspection and process validation
- [Synthetic example](references/synthetic-example.md) with expected states and checks
- [Modeling and rendering](references/model-and-render.md) for preserving holes, alignment and visibility

## Verification and limits

The local CLI workflow was tested on Windows with Python 3.13, KLayout 0.30.12 and Blender 5.2.1. The check covered a synthetic GDS round trip, process-state validation, four rendered scenes and the saved Blender project. Other operating systems, agent hosts and MCP integrations have not been tested end to end.

Run the two test suites independently. Substitute your KLayout executable name where needed.

```sh
python scripts/test_validate_process.py
klayout -b -r scripts/test_inspect_gds.py
```

**Privacy.** The bundled scripts run locally and make no network requests. Audit outputs contain file paths, layout text and reconstructable geometry. Keep proprietary inputs and generated files outside public repositories. Check your agent's data handling before sharing a design with it.

## License

[MIT](LICENSE) · Copyright © 2026 czechiuu

If this skill helps you illustrate a process, consider giving the repository a star on GitHub.
