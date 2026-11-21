# Library reuse in other CAD projects

The package name is `cdaprod-parametric-aluminum-extrusion`; its import namespace
is `pae`. It is completely standalone and does not depend on any ESP32-CAM code.

Use a pinned version or Git commit rather than copying source modules into
new projects. Once the new library's dimensions and exports are validated,
replace the consuming project's reference extrusion and mount in a separate
migration. Compare old and new STEP volumes, hole centers, and the installed
assembly pose before calling the migration compatible.

```python
from pae import profile_preset, extrusion, MountSpec, mounting_assembly
profile = profile_preset('2020-2O')
rail = extrusion(profile, length_mm=160)
parts = mounting_assembly(profile, MountSpec(face='+Y'), length_mm=160)
```

`ProfileSpec.from_json('path/to/profile.json')` accepts user-caliper-derived
custom slot geometries. An example configuration ships at
`examples/2020_two_opposed.json`; that example remains explicitly unverified.

For a rail with slots only on top and bottom, use `2020-2O`, with top defined
as +Y and bottom as -Y, or rotate the complete assembly to match actual
machine orientation. When adding an unfamiliar manufacturer's rail, create a
new profile ID and measure cavity dimensions rather than overriding all rails.
