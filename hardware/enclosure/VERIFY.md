# Mesh & Clearance Verification (`treeminder_case`)

All STL exports were generated from [`treeminder_case.scad`](treeminder_case.scad) with OpenSCAD `2021.01` (`--export-format binstl`) and verified directly against the exported binary STL files and [`treeminder.kicad_pcb`](treeminder.kicad_pcb) using Python 3 stdlib.

## Summary Table

| Deliverable STL | Format | Triangles | Vertices | Finite Coords | Undirected Edge Degree | Unbalanced Directed Edges | Min Triangle Area (mm^2) | Signed Volume (mm^3) | Bounding Box (mm) | `z_min >= 0` | Connected Components |
| --- | --- | ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: |
| `treeminder_case_base.stl` | Binary STL | 432 | 218 | True | `648` edges all degree `2` | 0 | `0.00160792` | `4099.8141` | `[0.0000, 42.8000] x [0.0000, 33.8000] x [0.0000, 8.8000]` | True | 1 |
| `treeminder_case_lid.stl` | Binary STL | 932 | 464 | True | `1398` edges all degree `2` | 0 | `0.00251297` | `3165.4350` | `[0.0000, 45.8000] x [0.0000, 36.8000] x [0.0000, 7.6000]` | True | 1 |
| `treeminder_fit_coupon.stl` | Binary STL | 328 | 164 | True | `492` edges all degree `2` | 0 | `0.1452` | `1767.9520` | `[0.0000, 42.8000] x [0.0000, 20.6000] x [0.0000, 8.8000]` | True | 1 |

Euler characteristics (`V - E + F`):
- `treeminder_case_base.stl`: `218 - 648 + 432 = 2` (closed genus-0 manifold)
- `treeminder_case_lid.stl`: `464 - 1398 + 932 = -2` (closed genus-2 manifold, two button access holes)
- `treeminder_fit_coupon.stl`: `164 - 492 + 328 = 0` (closed genus-1 manifold, one button gauge hole)

---

## Exact Commands & Outputs

### 1. STL Export (`OpenSCAD 2021.01`)

```bash
openscad --export-format binstl -D 'part="base"' -o treeminder_case_base.stl treeminder_case.scad
openscad --export-format binstl -D 'part="lid"' -o treeminder_case_lid.stl treeminder_case.scad
openscad --export-format binstl -D 'part="coupon"' -o treeminder_fit_coupon.stl treeminder_case.scad
```

OpenSCAD CGAL polyhedron checks (captured on stdout/stderr):
```text
   Top level object is a 3D object:
   Simple:        yes
   Vertices:      218
   Halfedges:     770
   Edges:         385
   Halffacets:    338
   Facets:        169
   Volumes:         2
...
   Top level object is a 3D object:
   Simple:        yes
   Vertices:      464
   Halfedges:    1392
   Edges:         696
   Halffacets:    476
   Facets:        238
   Volumes:         2
...
   Top level object is a 3D object:
   Simple:        yes
   Vertices:      164
   Halfedges:     492
   Edges:         246
   Halffacets:    172
   Facets:         86
   Volumes:         2
```

### 2. Binary STL Mesh Checks

Command:
```bash
python3 -c '
import struct, math
from collections import Counter, defaultdict, deque

def verify_stl(path):
    data = open(path, "rb").read()
    tri_count = struct.unpack("<I", data[80:84])[0]
    assert len(data) == 84 + 50 * tri_count
    verts, vlist, tris = {}, [], []
    dir_edges, undir_edges = Counter(), Counter()
    min_area, vol6 = float("inf"), 0.0
    xs, ys, zs = [], [], []
    all_finite = True
    for i in range(tri_count):
        vals = struct.unpack("<12fH", data[84+i*50:84+(i+1)*50])
        if not all(math.isfinite(v) for v in vals[:12]):
            all_finite = False
        p0, p1, p2 = vals[3:6], vals[6:9], vals[9:12]
        for p in (p0, p1, p2):
            xs.append(p[0]); ys.append(p[1]); zs.append(p[2])
        ax, ay, az = p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2]
        bx, by, bz = p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2]
        cx, cy, cz = ay*bz - az*by, az*bx - ax*bz, ax*by - ay*bx
        area = 0.5 * math.sqrt(cx*cx + cy*cy + cz*cz)
        if area < min_area:
            min_area = area
        vol6 += (p0[0]*(p1[1]*p2[2]-p1[2]*p2[1])
               - p0[1]*(p1[0]*p2[2]-p1[2]*p2[0])
               + p0[2]*(p1[0]*p2[1]-p1[1]*p2[0]))
        idx = []
        for p in (p0, p1, p2):
            k = (round(p[0], 6), round(p[1], 6), round(p[2], 6))
            if k not in verts:
                verts[k] = len(vlist)
                vlist.append(k)
            idx.append(verts[k])
        i0, i1, i2 = idx
        tris.append((i0, i1, i2))
        for u, v in ((i0, i1), (i1, i2), (i2, i0)):
            dir_edges[(u, v)] += 1
            undir_edges[(min(u, v), max(u, v))] += 1
    edge_hist = Counter(undir_edges.values())
    bad_undir = sum(1 for c in undir_edges.values() if c != 2)
    unbalanced = sum(1 for (u, v), c in dir_edges.items() if dir_edges.get((v, u), 0) != c)
    edge_to_tris = defaultdict(list)
    for ti, (i0, i1, i2) in enumerate(tris):
        for u, v in ((i0, i1), (i1, i2), (i2, i0)):
            edge_to_tris[(min(u, v), max(u, v))].append(ti)
    seen, comps = [False]*len(tris), 0
    for s in range(len(tris)):
        if seen[s]:
            continue
        comps += 1
        q = deque([s])
        seen[s] = True
        while q:
            cur = q.popleft()
            i0, i1, i2 = tris[cur]
            for u, v in ((i0, i1), (i1, i2), (i2, i0)):
                for nb in edge_to_tris[(min(u, v), max(u, v))]:
                    if not seen[nb]:
                        seen[nb] = True
                        q.append(nb)
    vol = vol6 / 6.0
    print(f"=== {path} ===")
    print(f"bytes={len(data)} triangles={tri_count} unique_vertices={len(vlist)}")
    print(f"all_finite={all_finite}")
    print(f"undirected_edge_degree_hist={dict(edge_hist)} non_2_edges={bad_undir}")
    print(f"unbalanced_directed_edges={unbalanced}")
    print(f"min_triangle_area_mm2={min_area:.6g} all_nonzero_area={min_area > 0}")
    print(f"signed_volume_mm3={vol:.4f} positive_volume={vol > 0}")
    print(f"bbox_mm=[{min(xs):.4f}, {max(xs):.4f}] x [{min(ys):.4f}, {max(ys):.4f}] x [{min(zs):.4f}, {max(zs):.4f}]")
    print(f"dims_mm=({max(xs)-min(xs):.4f}, {max(ys)-min(ys):.4f}, {max(zs)-min(zs):.4f})")
    print(f"z_min_ge_0={min(zs) >= 0.0} connected_components={comps}")

for f in ["treeminder_case_base.stl", "treeminder_case_lid.stl", "treeminder_fit_coupon.stl"]:
    verify_stl(f)
'
```

Output:
```text
=== treeminder_case_base.stl ===
bytes=21684 triangles=432 unique_vertices=218
all_finite=True
undirected_edge_degree_hist={2: 648} non_2_edges=0
unbalanced_directed_edges=0
min_triangle_area_mm2=0.00160792 all_nonzero_area=True
signed_volume_mm3=4099.8141 positive_volume=True
bbox_mm=[0.0000, 42.8000] x [0.0000, 33.8000] x [0.0000, 8.8000]
dims_mm=(42.8000, 33.8000, 8.8000)
z_min_ge_0=True connected_components=1
=== treeminder_case_lid.stl ===
bytes=46684 triangles=932 unique_vertices=464
all_finite=True
undirected_edge_degree_hist={2: 1398} non_2_edges=0
unbalanced_directed_edges=0
min_triangle_area_mm2=0.00251297 all_nonzero_area=True
signed_volume_mm3=3165.4350 positive_volume=True
bbox_mm=[0.0000, 45.8000] x [0.0000, 36.8000] x [0.0000, 7.6000]
dims_mm=(45.8000, 36.8000, 7.6000)
z_min_ge_0=True connected_components=1
=== treeminder_fit_coupon.stl ===
bytes=16484 triangles=328 unique_vertices=164
all_finite=True
undirected_edge_degree_hist={2: 492} non_2_edges=0
unbalanced_directed_edges=0
min_triangle_area_mm2=0.1452 all_nonzero_area=True
signed_volume_mm3=1767.9520 positive_volume=True
bbox_mm=[0.0000, 42.8000] x [0.0000, 20.6000] x [0.0000, 8.8000]
dims_mm=(42.8000, 20.6000, 8.8000)
z_min_ge_0=True connected_components=1
```

### 3. Component Courtyard & Keepout Clearance Check

Command (checking `lid_bosses` against all 17 `F.CrtYd` bounding boxes in `treeminder.kicad_pcb` and the antenna keepout `x=108.5..128.5, y=101.0..107.5`):
```bash
python3 -c '
with open("treeminder.kicad_pcb") as f: text = f.read()
import math
def parse_sexpr(s):
    tokens, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c.isspace(): i += 1
        elif c in "()": tokens.append(c); i += 1
        elif c == "\"":
            j = i + 1
            while j < n and s[j] != "\"":
                j += 2 if s[j] == "\\" else 1
            tokens.append(s[i+1:j]); i = j + 1
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in "()": j += 1
            tokens.append(s[i:j]); i = j
    stack = [[]]
    for tok in tokens:
        if tok == "(": new = []; stack[-1].append(new); stack.append(new)
        elif tok == ")": stack.pop()
        else: stack[-1].append(tok)
    return stack[0][0]
tree = parse_sexpr(text)
def xform(cx, cy, ang, x, y):
    r = math.radians(ang)
    return cx + x*math.cos(r) + y*math.sin(r), cy - x*math.sin(r) + y*math.cos(r)
crts = {}
for node in tree:
    if isinstance(node, list) and node and node[0] == "footprint":
        ref, cx, cy, ang, pts = "?", 0.0, 0.0, 0.0, []
        for sub in node[1:]:
            if isinstance(sub, list):
                if sub[0] == "at":
                    cx, cy = float(sub[1]), float(sub[2])
                    ang = float(sub[3]) if len(sub) > 3 else 0.0
                elif sub[0] == "property" and sub[1] == "Reference": ref = sub[2]
                elif sub[0] == "fp_text" and sub[1] == "reference": ref = sub[2]
                elif sub[0] in ("fp_line", "fp_rect", "fp_poly"):
                    layer, lpts = "", []
                    for k in sub[1:]:
                        if isinstance(k, list):
                            if k[0] == "layer": layer = k[1]
                            elif k[0] in ("start", "end"): lpts.append((float(k[1]), float(k[2])))
                            elif k[0] == "pts":
                                for xy in k[1:]:
                                    if isinstance(xy, list) and xy[0] == "xy":
                                        lpts.append((float(xy[1]), float(xy[2])))
                    if layer == "F.CrtYd":
                        pts.extend([xform(cx, cy, ang, x, y) for x,y in lpts])
        if pts:
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            crts[ref] = (min(xs), max(xs), min(ys), max(ys))
lid_bosses_px = {"TL": (0.3, 22.2, 2.5, 25.8), "TR": (36.2, 26.6, 38.7, 29.6), "BL": (0.3, 5.2, 2.5, 8.4), "BR": (33.6, 5.4, 35.8, 8.8)}
ant_kx = (108.5, 128.5, 101.0, 107.5)
for name, (px0, py0, px1, py1) in lid_bosses_px.items():
    kx0, kx1, ky0, ky1 = 100.0 + px0, 100.0 + px1, 130.0 - py1, 130.0 - py0
    min_gap, closest = float("inf"), None
    for ref, (cx0, cx1, cy0, cy1) in crts.items():
        gap = math.hypot(max(0.0, cx0 - kx1, kx0 - cx1), max(0.0, cy0 - ky1, ky0 - cy1))
        if gap < min_gap: min_gap, closest = gap, ref
    agap = math.hypot(max(0.0, ant_kx[0] - kx1, kx0 - ant_kx[1]), max(0.0, ant_kx[2] - ky1, ky0 - ant_kx[3]))
    print(f"Lid boss {name}: kicad=[{kx0:.2f}..{kx1:.2f}]x[{ky0:.2f}..{ky1:.2f}], min_courtyard_gap={min_gap:.2f}mm (to {closest}), antenna_keepout_gap={agap:.2f}mm")
'
```

Output:
```text
Lid boss TL: kicad=[100.30..102.50]x[104.20..107.80], min_courtyard_gap=1.10mm (to C4), antenna_keepout_gap=6.00mm
Lid boss TR: kicad=[136.20..138.70]x[100.40..103.40], min_courtyard_gap=6.33mm (to J2), antenna_keepout_gap=7.70mm
Lid boss BL: kicad=[100.30..102.50]x[121.60..124.80], min_courtyard_gap=0.40mm (to SW1), antenna_keepout_gap=15.32mm
Lid boss BR: kicad=[133.60..135.80]x[121.20..124.60], min_courtyard_gap=0.60mm (to SW2), antenna_keepout_gap=14.62mm
```


## Independent Hermes recheck

Hermes re-parsed the three exported binary STLs with stdlib `struct`: triangle counts matched file size, all coordinates finite, every undirected edge used exactly twice, directed edges balanced, minimum triangle area non-zero, signed volume positive, bbox `z_min = 0`, and one connected component per part. Results matched the table above.

OpenSCAD 2021.01 re-export from the committed `.scad` reproduced `treeminder_case_base.stl` and `treeminder_fit_coupon.stl` byte-for-byte. `treeminder_case_lid.stl` had the same 932 triangles and identical sorted triangle vertex sets after re-export; only binary triangle ordering differed.
