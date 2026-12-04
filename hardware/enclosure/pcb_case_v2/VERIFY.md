# PCB case v2 verification

Independent STL checks run in the public repo:

| STL | Triangles | Finite coords | Non-manifold edges | Unbalanced directed edges | Positive volume (mm³) | Bounding box (mm) | Components |
|---|---:|---|---:|---:|---:|---|---:|
| `treeminder_pcb_case_bottom_v2.stl` | 2470 | yes | 0 | 0 | 10530.12 | 58 × 35 × 25 | 1 |
| `treeminder_pcb_case_top_v2.stl` | 1698 | yes | 0 | 0 | 7712.62 | 58 × 35 × 18 | 1 |
| `treeminder_pcb_case_plate_v2.stl` | 4168 | yes | 0 | 0 | 18242.74 | 58 × 81 × 25 | 2 |

All had `z_min >= 0` and non-zero triangle areas. The two-component plate is expected: it contains the lower body and lid in print orientation.

Original AGY notes also report eroded 0.02 mm assembled body/lid collision = 0 mm³ and electronics clearance check = 0 collisions. Those were reviewed as reports, not independently rerun here.

No slicer run or physical fit test was performed.
