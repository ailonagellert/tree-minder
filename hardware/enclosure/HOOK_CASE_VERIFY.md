# Corrected hook case verification

## Mesh checks

| STL | Triangles | Finite coords | Non-manifold edges | Unbalanced directed edges | Positive volume (mm³) | Bounding box (mm) | Components |
|---|---:|---|---:|---:|---:|---|---:|
| `treeminder_case_probe_hook_base.stl` | 1844 | yes | 0 | 0 | 9956.29 | 56.4 × 75.4 × 12.8 | 1 |
| `treeminder_case_probe_hook_lid.stl` | 1992 | yes | 0 | 0 | 8280.95 | 45.8 × 78.4 × 13.4 | 1 |
| `treeminder_case_probe_hook_coupon.stl` | 688 | yes | 0 | 0 | 5295.33 | 56.4 × 49.9 × 8.8 | 1 |

All had `z_min = 0`, non-zero triangle areas and one connected component.

## Source reproduction

OpenSCAD re-export from the corrected `treeminder_case_probe_hook.scad` was compared against the shipped STLs by sorted rounded triangle vertex sets (4 decimal places):

- base: geometry match
- lid: geometry match
- coupon: geometry match

Binary byte order can differ between OpenSCAD runs; sorted triangle geometry matched.

## Not verified

No slicer run, physical print, tree-stand fit measurement, water ingress test, RF/antenna test or drop test was performed.
