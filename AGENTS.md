# Codex/engineering contributor instructions — Parametric Aluminum Extrusion

Owner: David Cannan (`Cdaprod`). Target default branch: `main`.

## Objective

Maintain a reusable, parametrically generated and measurement-traceable
CadQuery library for commercial aluminum extrusion profiles and compatible
mounting hardware. Deliver real editable source, CAD BREP-derived geometry,
STEP, STL, offline 3D viewers, documentation and preview images. Prioritize
actual validated engineering deliverables over proposals or scaffolding.

## Hard rules

1. Always preserve independent `ProfileSpec` (section and face topology),
   `TSlotSpec` (female cavity shape), and `MountSpec` (male fasteners/plates).
   Different suppliers' 2020 profiles are not interchangeable just because
   the outside dimensions match. Never upscale a section blindly.
2. Do not assert any unmeasured physical dimensions, threads, load ratings,
   clip fatigue, torque values, or manufacturer compatibility. Append measured
   values and source/provenance to `docs/FIT_REGISTER.csv` when obtained.
3. Maintain 2020 two-**opposed**-slot (+Y/-Y), 4040 dual-slot-face (+Y
   transverse centers -10/+10), face transform and hole pitch tests.
4. Keep mounting plate flush against the extrusion bearing datum. The shallow
   tongue is *only* for indexing; metal T-nuts provide actual clamping force.
   No overlap between rail solid and printed bracket, except intended zero-gap
   datum contact. A standalone undercut T-head key must not be stacked with
   integral tongue mounts.
5. Preserve inherited historical source project; migrate consumers only after
   explicit regression verification. Do not modify the original project simply
   to build this standalone library.
6. Regenerate actual CAD-derived PNG previews for every changed deliverable.
   Embed previews in Markdown using relative image links to previews/name.png;
   verify files exist. Do not replace renders with AI illustrations.
7. All CAD releases must include at least source, STEP, STL, verification
   output and images; provide a downloadable ZIP when delivering externally.
8. Complete and run the tests, inspect valid solid count and collision checks;
   publish fit claims separately from CAD-only checks.
9. If editing via GitHub, finish accepted changes on `main` unless explicitly
   instructed otherwise. Do not force-push unrelated changes.
10. Do not use AWS or boto3 in code, docs, or infrastructure.
11. All dimensions in mm. Use section constraints, datum relationships,
    degrees of freedom and measurable tolerances in engineering documentation.
12. Keep code changes and Codex instructions cumulative: never silently remove
    original constraints when refining a requirement or a prompt.

## Pre-release verification

From repo root (after `pip install -e '.[dev,viewer]'`):

```bash
python -m pytest
pae build --profile 2020-2O --length 120 --out out/2020-2O
pae build --profile 4040-2F --length 120 --out out/4040-2F
python scripts/verify_release.py
```

The checked-in STEP/STL and PNG files are published illustrative candidates;
regenerate them for each actual release. Keep experimental artifacts under
ignored `out/` until accepted. Remember that passing CAD is not the same as
passing fit or mechanical qualification.
