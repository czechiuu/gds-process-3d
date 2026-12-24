# Layout audit and state files

Run the commands below from the skill directory. Substitute your own paths, use a separate working directory for each design, and choose new output names. The two core tools run locally. Neither one installs software, contacts a service, or renders a model.

## 1. Inspect a layout

The inspector uses KLayout's embedded Python module `pya`. Use a KLayout executable with Python support. An ordinary Python interpreter without `pya` cannot run this macro.

```sh
klayout -b -r scripts/inspect_gds.py -rd input=device.gds -rd output=audit.json
klayout -b -r scripts/inspect_gds.py -rd input=device.gds -rd output=audit-top.json -rd cell=DEVICE
```

Use your installed executable name, such as `klayout_app.exe` on Windows. Quote the entire `input=...` or `output=...` argument when its path contains spaces. For a Windows GUI build, wait for the process to finish, check its exit code, then open the JSON. For example, with filenames as above in PowerShell:

```powershell
$p = Start-Process -FilePath $env:KLAYOUT_BIN -ArgumentList '-b -r scripts/inspect_gds.py -rd input=device.gds -rd output=audit.json' -Wait -PassThru -WindowStyle Hidden
if ($p.ExitCode -ne 0) { throw "KLayout failed" }
Get-Content -Raw audit.json | ConvertFrom-Json | Select-Object status, selected_cell
```

The macro accepts a file with a `.gds` extension. It refuses to overwrite the source or an existing output. Check these version 1 fields before using the geometry.

| Field | How to use it |
| --- | --- |
| `source_path`, `source_sha256` | Confirm the intended input revision. Keep the path private when sharing. |
| `dbu_um`, `coordinate_unit` | The database unit is in micrometers. Exported coordinates are already in µm. |
| `top_cell_candidates`, `selected_cell` | If the selection is ambiguous, `status` is `needs_cell_selection` and `layers` is empty. Select a cell explicitly and rerun with a fresh output name. |
| `layers["layer/datatype"]` | When `status` is `ready`, inspect original shape count, merged polygon count, holes, net area, bounds, polygons and text. |
| `polygons[]` | Each entry contains `hull_um`, `holes_um`, `area_um2` and `bbox_um`. Treat inner loops as holes. |
| `texts[]` | Text, source cell and position are annotations. Exclude them from material geometry. |

Recursive instance transformations are applied before merging within a layer/datatype pair. The union can have fewer polygons than the source. Verify net area, boundaries and holes. The merged polygons do not carry per-instance provenance. Keep a separate mapping if individual instances must remain identifiable.

## 2. Define the process

Use `process_plan.json` only when at least part of the order is known. An unordered audit is a valid stopping point if fabrication records are missing. The [synthetic walkthrough](synthetic-example.md) shows how to generate a complete example file.

| Field | Required value |
| --- | --- |
| `schema_version` | Integer `1` |
| `source.gds_sha256`, `source.cell` | The digest and selected cell from the audit |
| `parts[]` | Nonempty list of independently retained or removed objects |
| `parts[].id`, `material` | Unique ID and a material name. Use an explicit unknown with pending status when appropriate. |
| `parts[].source.kind` | `gds`, `cad` or `schematic` |
| `parts[].source.layer_key` | Required for GDS only, for example `61/4` |
| `physical_thickness_um` | Positive finite number or `null` |
| `display_thickness_um`, `display_z_um` | Positive finite display thickness and finite display elevation |
| `status`, `evidence` | For each part and step, `confirmed`, `schematic` or `pending`, with the source or reason |
| `initial_present` | List of part IDs present before the first step |
| `steps[]` | Explicitly ordered nonempty list. Each step has a unique `id` and a `title`. |
| `steps[].phase` | `fabrication`, `assembly`, `release` or `operation` |
| `steps[].add`, `steps[].remove` | Arrays of part IDs, possibly empty |

Record physical elevations, local masks, CAD registration, motion and display settings separately when required. Two parts that share a source layer need explicit regions if only one is removed.

## 3. Calculate visible parts

```sh
python scripts/validate_process.py process_plan.json --output process_states.json
```

The output preserves the sequence, with `added`, `removed` and `present` in each state. Pending parts and steps appear in `pending` and set `status` to `requires_confirmation`. Otherwise the status is `ready_for_preview`. The validator checks the format of the digest. Compare it with the source bytes and verify the cell and layer keys independently.

Duplicate IDs, unknown references, adding an existing part, removing an absent part, conflicting changes, invalid dimensions and overwrites are rejected. An operation step requires a separate pose model for any motion. Review evidence and rendered geometry before accepting a figure.

## Data handling

Audit files can reconstruct the design. They contain the source path, geometry, text, cell names and digest. Process files may contain confidential notes. Keep these outputs local unless their owner chooses to share them. Use generated synthetic inputs for public examples.
