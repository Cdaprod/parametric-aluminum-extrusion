<!-- cdaprod:branding:start -->
<p align="center">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo.svg#gh-light-mode-only" alt="Cdaprod/" width="80%">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo-dark.svg#gh-dark-mode-only" alt="Cdaprod/" width="80%">
</p>
<!-- cdaprod:branding:end -->

# Parametric Aluminum Extrusion

**Reusable 3D CAD geometry for aluminum extrusion rails, T-slot interfaces, keys and brackets.**

Maintained by **David Cannan (Cdaprod)** · Python + CadQuery · version **0.1.0**

> **Engineering prototype — physical fit unverified.** The current T-slot
> cavity is a photo-derived V5 reference recovered from an earlier Cdaprod
> project. The two-opposed-slot 2020 configuration represents the requested
> face arrangement, but no caliper-confirmed measurements or real T-nut fit
> data have been recorded. These are not manufacturer-certified rails.

## Actual CAD previews

These images are rendered from the same CAD solids used to export STEP and STL.
They are embedded directly in Markdown with relative file paths.

### 2020: slots on two opposing faces

![2020 two-opposed-slot extrusion end profile from actual CAD](previews/2020-2O_section.png)

![2020 opposed-slot rail with two-M5 indexed mounting bracket](previews/2020-2O_mount_assembly.png)

### 4040: two parallel slots on one face

![4040 dual-slot-face extrusion end profile from actual CAD](previews/4040-2F_section.png)

![4040 face with dual-channel four-M5 indexed bracket](previews/4040-2F_mount_assembly.png)

### Standalone sliding T-slot key

![Actual CAD render of standalone T-head alignment key](previews/2020-2O_standalone_key.png)

**Offline interactive 3D:** [2020 rail + mounting hardware](viewer/2020-2O.html)
· [4040 rail + mounting hardware](viewer/4040-2F.html).
Each HTML viewer includes its own JavaScript and works without an internet
connection after download. The viewer's rail, bracket, nominal screw and nut
envelopes can be toggled independently. STEP files are in [`step/`](step/),
print-oriented candidate STLs in [`stl/`](stl/).

## Why this repository exists

The original [ESP32-CAM-MB-Parametric-Frame-Monitor](https://github.com/Cdaprod/ESP32-CAM-MB-Parametric-Frame-Monitor)
project created a parameterized 2020/4040 mounting adapter, T-slot alignment
key, T-nut envelopes, and M4 camera pivot. This library isolates those reusable
components so that future printers, cameras, CNC controllers, embedded devices,
DIN interfaces, and enclosures can share the same tested geometry generation.

The upstream project and its V010 assembly are preserved unchanged. No claim is
made that this generic library is already physically qualified or that its
output exactly reproduces a particular manufacturer's extrusion die.

## Install and build

Python 3.10+; CadQuery 2.4+ recommended. Use a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev,viewer]'
python -m pytest
pae presets
pae build --profile 2020-2O --length 120 --face +Y --out out/2020-2O
pae build --profile 4040-2F --length 120 --face +Y --out out/4040-2F
```

Use `python -m pae ...` if the `pae` executable is not on `PATH`.

To build from physically measured cross-section parameters:

```bash
pae build --config examples/2020_two_opposed.json --length 160 --out out/my-rail
```

To generate an extended 4040 bracket with eight M5 screw locations:

```bash
pae build --profile 4040-2F --length 180 --screws 4 --pitch 30 --out out/4040-extended
```

To produce a flat mounting plate without the historical M4 camera-arm pivot,
use `--no-pivot`. To omit the indexing tongues, use `--tongue none`.

## Built-in profile topology

| Profile ID | Cross-section | Slotted face centers | Scope |
|---|---:|---|---|
| `2020-2O` | 20 × 20 | +Y 0; -Y 0 | **First physical fit target** |
| `2020-2A` | 20 × 20 | +Y 0; +X 0 | Adjacent 2-slot reference |
| `2020-4` | 20 × 20 | all four faces at 0 | 4-slot reference |
| `2040-6` | 20 × 40 | +/-Y 0; +/-X -10,+10 | 6-slot topology reference |
| `4040-2F` | 40 × 40 | +Y -10,+10 | Migrated dual-slot-face reference |
| `4040-8` | 40 × 40 | two slots on each face | 8-slot topology reference |

These are **project-local preset IDs** rather than industry-standard part codes.
Different manufacturer's slot series are not mechanically interchangeable by
name alone. Per-profile explicit slot dimensions and physical measurement
provenance remain essential.

## Public Python API

```python
from pae import profile_preset, extrusion, MountSpec, mounting_bracket, mounting_assembly

profile = profile_preset('2020-2O')
rail = extrusion(profile, length_mm=160)
mount = MountSpec(face='+Y', screw_count_per_slot=2, screw_pitch_mm=30)
mount_part = mounting_bracket(profile, mount)  # local mating-face coordinates
assembly = mounting_assembly(profile, mount, length_mm=160)  # world coordinates
```

## Repository layout

```text
src/pae/                  versionable reusable CAD Python package
  specs.py                face topology, slot and section specifications
  profiles.py             exact BREP rail construction
  mounts.py               keys, brackets, M5 fastener envelopes, assembly transforms
  export.py               STEP, STL, PNG and standalone offline HTML generation
  cli.py                  command-line interface
examples/                  inspectable JSON custom profile specifications
tests/                     geometry, topology, mating, artifact validation
step/                      real reference STEP exports
stl/                       real reference STL exports
previews/                  actual geometry-derived PNG renders
viewer/                    complete offline rotatable 3D references
docs/                      dimension contract, fit register and provenance
.github/workflows/         automated geometry build/test checks
```

## Fit and release policy

All geometry is parametrically generated and BREP-validated. Tests check the
selected slot topology, nominal hole centers, plate dimensions, valid connected
solids, and absence of rail/bracket solid intersection for supported faces.
**This does not prove a physical rail fit, thread engagement, FDM strength,
fastener preload, deflection, vibration resistance or machine travel safety.**
Use the [cumulative fit register](docs/FIT_REGISTER.csv) and
[dimensional contract](docs/DIMENSIONAL_CONTRACT.md) to track actual measurements.

See [integration](docs/INTEGRATION.md) for consuming this library from another
project, and [provenance](docs/PROVENANCE.md) for source attribution.

---

*Cdaprod · parametric design, verifiable geometry, reproducible engineering.*
