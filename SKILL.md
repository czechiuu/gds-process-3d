---
name: gds-process-3d
description: Build editable 3D models and fabrication figures from GDS/GDSII layouts, layer maps and process records with KLayout and Blender. Use for layer-by-layer fabrication, assembly, release, exploded views and operating-state illustrations. Audit geometry and flag missing process evidence before modeling. Excludes mask sign-off and electrical simulation.
license: MIT
---

# GDS Process 3D

Build one editable model from the layout. Derive each state from the same geometry so that the only visible changes are the ones supported by the process record. Match the requested deliverables and the language of the user.

## 1. Establish the inputs and execution route

- Locate the selected layout, layer map, process notes, existing CAD or Blender model, and any visual references. Prefer the latest confirmed corrections. Use styling references for presentation only.
- Resolve paths to bundled files from this skill's root. Keep source files and approved outputs intact. Write results into a fresh working directory outside the skill.
- Check which tools the host actually exposes. Use an available CAD or Blender MCP integration, an authorized local command line, or a combination. For CLI discovery, run `python scripts/check_environment.py` from the skill root. This checks executable locations. Inspect MCP capabilities through the host separately. Respect any user restriction on execution method.
- If a tool is unavailable, complete the supported stages. Report the missing capability and remaining output. Never substitute the synthetic example for the supplied design.

## 2. Audit the layout before giving it a process history

Use [the KLayout inspector](scripts/inspect_gds.py) or an equivalent parser. See [commands and schemas](references/contracts.md) for invocation details and the expected fields.

- Verify the file hash, database unit, top-level cells and instance transformations. If there is more than one possible top cell, present the candidates and resolve the selection before modeling. Establish the intended region before cropping any layout.
- Check each layer/datatype pair separately. Preserve boundaries, holes, clearances, traces, pads and disconnected islands. Record polygon counts, hole counts, bounds and net area. Treat text as annotation.
- Record confirmed facts, conflicts and unresolved items in a short source audit. A layer number, color or stacking order in a viewer cannot establish material, polarity, retained area or fabrication order. Check local cross-sections where patterns overlap or terminate.
- With geometry alone, deliver an unordered layer preview and the unresolved questions. Ask together for the missing mappings, polarity, local stack and sequence. Do not invent steps to satisfy a validator.

When explicit steps exist, build `process_plan.json` and a readable step table. Include each addition, removal, retained part, evidence and uncertainty. Represent unknown physical thickness as `null`. Keep display thickness and offsets separate.

Use [the state validator](scripts/validate_process.py) to calculate cumulative membership. Compare the selected cell, file hash and layer keys with the actual audit before building. A pending item requires a visible qualification. A valid state list establishes internal consistency only.

## 3. Build and preview

Read [modeling and rendering notes](references/model-and-render.md) when constructing geometry or diagnosing a render.

- Create a shared mesh or CAD part for each independently retained or removed region. Track the part ID, source cell, layer/datatype, material, role and dimensions. For partial removal, split the source geometry along the documented mask boundary first.
- Use the audited polygons and holes. Preserve contacts and layer order when exaggerating thickness. Check part coordinates and mating features against the design. Document additions supported by sources outside the GDS.
- Link parts into each state according to `states[].present`. Distinguish the manufactured, released, assembled and operating configurations. Separate measured poses, simulation output and design intent. A flat comparison after release needs an explicit label if the free shape is unknown.
- Preview the sequence with one camera, scale, illumination and material palette. A white background, oblique orthographic view and soft shadows work well for an initial comparison. Use close-ups or sections for tiny features.
- Prefer a horizontal timeline for a few steps. For longer flows, use clearly numbered rows or multiple pages. Generate requested exploded views from the same model, preserving registration and continuous features. Keep labels and arrows editable in SVG or presentation objects.

Show a low-resolution preview and any open decisions before the final render when the order or visual direction still needs agreement. Honor requested review points. Continue directly when the user has already confirmed them.

## 4. Verify and deliver

Reopen the saved model and inspect actual renders at their intended size. Compare hole topology, fine features, contacts, alignment, cumulative part membership, framing and legibility across the sequence. For appearance-only changes, ensure geometry, transforms and camera remain fixed.

For a complete figure request, provide the editable model, reproducible scripts and resources, an overview, individual clean renders, editable labels, and a brief record of sources and assumptions. Mark exaggerated dimensions as schematic. If transparency is requested, inspect the alpha channel and shadows over a contrasting background. State which checks actually ran.

## 5. Try a bundled example

- For layer stacks and static models, see the [model gallery](examples/gallery/README.md). Its preparation and Blender export scripts use the named synthetic examples only. For a request to try the skill without a private file, the spiral inductor shows how the center connection runs beneath the winding.
- For a fabrication sequence with release and an exploded view, see the [cantilever](examples/cantilever/README.md).
- For a removable fixture using different datatypes on one layer, see the [assembly walkthrough](references/synthetic-example.md).

Use each example's settings only for the corresponding design.
