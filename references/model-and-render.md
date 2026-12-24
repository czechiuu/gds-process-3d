# Modeling and rendering notes

## Geometry and units

1. Resolve arrays, rotations, reflections, magnification and nested instances before extrusion. Keep a provenance map if grouped instances must remain traceable after merging.
2. Convert the audited micrometer coordinates to a chosen scene scale once. Check a known distance in the saved model. The database unit applies to the original integer coordinates only.
3. Build each exterior from `hull_um` and its interior boundaries from `holes_um`. Verify the cap area against the net polygon area, then inspect selected openings from both sides. A bounding box does not preserve a failed polygon. Report the layer, location and reason for any geometry failure.
4. Merge only regions that the process treats as one object. With transparent layers, internal coplanar surfaces between independently extruded pieces may become visible. Remove duplicate interfaces in the model. Avoid unrecorded buffering, filling or smoothing.
5. Where the process removes part of a continuous layer, split the retained and removed regions using an explicit mask. Preserve both in the editable master model.

## Scene structure and state

Link the same parts to multiple scenes or collections. A global visibility change on a linked object can affect other scenes. Check object membership after building each step.

Keep the true dimensions, display exaggeration and exploded-view offsets independent. Changing apparent thickness should preserve the intended contacts. If a local stack differs across regions, use local elevations and sections to explain it. Check coordinate registration before adding external CAD parts.

A CAD pose may represent a design target. Use evidence for the manufactured state, the free shape after release and any subsequent motion. A rigid part keeps its shape. Deform only the regions for which the motion model provides a basis. If an operation changes a pose without changing part membership, use a separate pose transform or animation.

Preserve transform channels when linking or copying geometry. Repeated matrix decompositions may introduce small rotations. Choose tolerances from the feature size and coordinate precision. Diagnose a mismatch before changing a tolerance.

## Readability and materials

Preview a state with both the largest extent and the smallest relevant feature. Frame the union of all compared states. A shared orthographic camera makes changes easier to compare. Match a requested perspective by moving the camera, keeping the coordinate handedness intact.

Use consistent materials for repeated parts. Distinguish different materials with the same appearance using labels. Treat optical properties without measurement data as illustrative.

If transparent parts render incorrectly, inspect the following in order.

- Check exterior and hole-wall normals, duplicate surfaces, physical thickness and the geometry underneath.
- Check how the shader models transmission. Applying internal-reflection logic to rays that passed straight through an interface can introduce dark mirror-like regions.
- Compare the environment seen by reflected and transmitted rays with the camera background. Check alpha, premultiplication and color management against a contrasting background.
- Verify the renderer version and available nodes. Use a cross-section or inset to expose hidden geometry while preserving layer order.

Group environmental objects separately from fabricated parts. Show them only in relevant states. Keep display effects removable. Avoid using retouching to conceal geometry errors.

## Execution routes

For MCP, inspect the host's available commands, accepted file scope and result format. Confirm the reported files exist and open. Do not assume a service name, port or tool signature. For a local CLI, use trusted executables and code, pass paths as separate arguments, check the process exit status and inspect the resulting files. The synthetic demo illustrates this route.

Keep a reproducible record of tool versions, units, input revision, output resolution and any simplifications. Reopen the saved project and review the overview and individual renders. Check registration and label placement at final size.
