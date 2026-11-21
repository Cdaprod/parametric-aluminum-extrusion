# Mechanical geometry contract — V001

All dimensions are in millimeters. The extrusion's longitudinal axis is +Z,
with its cross-section centered on (X=0,Y=0). A `FaceSlot('+Y',x)` indicates
an opening through the +Y face at global X=x, and a `FaceSlot('+X',y)` is through
the +X face at global Y=y. `-X` and `-Y` follow the same convention.

## Distinguish profile topology from slot geometry

- `ProfileSpec`: bounding width/height, available slotted faces, transverse
  slot centers, optional center-bore diameter, geometry provenance.
- `TSlotSpec`: slot mouth width, lip depth, undercut head width, inner cavity
  depth, and the original V5-derived flank transition. Never assume a slot
  opening defines an entire industry-standard profile series.
- `MountSpec`: screw pattern, plate dimensions, counterbores, locating-tongue
  implementation, mounting face, and optional camera pivot.

The provided defaults `mouth=6.20`, `head=10.50`, `lip=1.50`, `slot_depth=6.80`
are recovered from a photo-derived V5 reference in the source project, **not**
measured against the new physical 2020 two-opposed-slot extrusion.

## Parameter relationships

For channel centers `c_i`, axial M5 screw count per channel `n`, screw pitch
`P`, edge margin `e`, and end margin `m`:

- `screw_station[j] = (j - (n - 1)/2) * P` for `j=0..n-1`
- `plate_width = max(c_i) - min(c_i) + 2*e`
- `plate_length = (n-1)*P + 2*m`
- `count_M5 = n * len(c_i)`
- `tongue_gap = [screw_i + nut_length/2 + clearance,
                 screw_(i+1) - nut_length/2 - clearance]`

Default 2020: one channel, two M5 fastener stations, 18 x 54 x 6 mm plate.
Default 4040: two parallel channels at X=±10, four M5 fasteners, 38 x 54 x 6 mm plate.

## Mechanical installation constraints

1. Mounting plate bears directly on aluminum face at the nominal datum.
2. Mouth-entry ribs stop short of the slot lip undercut; default projection is
   1.0 mm under a nominal 1.5 mm lip depth. They locate, but do not clamp.
3. Metal M5 T-nuts supply clamp preload. Reference envelope geometry does not
   imply verified product dimensions or actual threads.
4. An undercut standalone key or a sliding T-head tongue must enter from an
   accessible extrusion end. Do not stack the standalone key with integral ribs.
5. The M4 camera-arm pivot is retained as a legacy option, not a generic
   extrusion requirement. Disable using `--no-pivot`.
6. Any loaded mounting joint still needs physical fit and mechanical testing.

## Structural and mass limitations

The returned extrusion is a geometrically accurate BREP **of the configured
parameters**, not necessarily the manufacturer's part. It does not model alloy,
wall-thickness verification, surface finish, manufacturing tolerances, thread
pullout, extrusion extrusion-die radii or stiffness. Do not use computed volume
or section area to assert load rating or mass without establishing the actual
cross-section, material density and tolerances.
