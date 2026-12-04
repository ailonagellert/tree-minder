# Probe-head case verification

## Mesh checks

Each exported binary STL was parsed with Python stdlib `struct`:

| STL | Triangles | Finite coords | Non-manifold edges | Unbalanced directed edges | Positive volume | Bounding box (mm) | Components |
|---|---:|---|---:|---:|---|---|---:|
| `treeminder_case_probe_base.stl` | 1068 | yes | 0 | 0 | 8367.43 | 42.8 × 75.4 × 12.8 | 1 |
| `treeminder_case_probe_lid.stl` | 1992 | yes | 0 | 0 | 8280.95 | 45.8 × 78.4 × 13.4 | 1 |
| `treeminder_case_probe_coupon.stl` | 436 | yes | 0 | 0 | 2564.84 | 42.8 × 34.2 × 8.8 | 1 |

All had `z_min = 0`, non-zero triangle areas and one connected component.

## Source reproduction

OpenSCAD 2021.01 re-export from `treeminder_case_probe.scad` was compared against the shipped STLs by sorting rounded triangle vertex sets:

- base: identical geometry, 1068 triangles
- lid: identical geometry, 1992 triangles
- coupon: identical geometry, 436 triangles

Binary byte order can differ between OpenSCAD runs; sorted triangle geometry matched.

## Not verified

No slicer run, physical print, probe fit measurement, water ingress test, RF/antenna test or drop test was performed. The probe dimensions are assumptions from the older case CAD and photos.
