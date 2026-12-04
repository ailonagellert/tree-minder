# TreeMinder Hook Probe-Head Case Verification

## Mesh checks

Each exported binary STL was parsed directly with Python stdlib `struct` and checked for file-size consistency (`84 + 50 × triangles`), finite coordinates, manifold edges (undirected edge degree = 2), balanced directed edges, non-zero triangle area, positive signed volume, bounding box (`z_min >= 0`), and single connected component:

| STL | File size (B) | Triangles | Finite coords | Non-manifold edges | Unbalanced directed edges | Min tri area (mm²) | Positive volume (mm³) | Bounding box (mm) | `z_min` | Components |
|---|---:|---:|---|---:|---:|---:|---:|---|---:|---:|
| `treeminder_case_probe_hook_base.stl` | 97484 | 1948 | yes | 0 | 0 | 7.25e-6 | 10237.67 | `56.40 × 81.30 × 12.80` | `0.0000` | 1 |
| `treeminder_case_probe_hook_lid.stl` | 99684 | 1992 | yes | 0 | 0 | 6.47e-5 | 8280.95 | `45.80 × 78.40 × 13.40` | `0.0000` | 1 |
| `treeminder_case_probe_hook_coupon.stl` | 34484 | 688 | yes | 0 | 0 | 2.67e-5 | 5295.33 | `56.40 × 49.90 × 8.80` | `0.0000` | 1 |

## OpenSCAD re-export geometry comparison

Re-exported `base`, `lid`, and `coupon` from `treeminder_case_probe_hook.scad` using OpenSCAD 2021.01 and compared sorted rounded triangle vertex sets (`4` decimal places) against the shipped STLs:

- `treeminder_case_probe_hook_base.stl`: exact geometry match (`1948` triangles)
- `treeminder_case_probe_hook_lid.stl`: exact geometry match (`1992` triangles)
- `treeminder_case_probe_hook_coupon.stl`: exact geometry match (`688` triangles)

## Assembled collision checks (Blender 4.5.15 LTS Boolean intersect)

Transformed the printed STLs back into assembly coordinates (`Base: Y - 41.6`, `Lid: rot_x(180) + (-1.5, 35.3, 16.4)`) and ran Boolean `INTERSECT` checks against the lid, reference PCB/keepouts (`pcb_ref`), and reference probe (`probe_ref`):

- `Base vs Lid`: `0` intersecting vertices, `0.0 mm³` overlap
- `Base vs PCB/Keepouts`: `0` intersecting vertices, `0.0 mm³` overlap
- `Base vs Probe`: `0` intersecting vertices, `0.0 mm³` overlap

## Not verified

No slicer run, physical 3D print, physical tree-stand rim fit measurement, physical probe fit measurement, water ingress test, RF/antenna detuning test, thermal test, or drop test was performed.
