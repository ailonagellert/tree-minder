// Parametric 3D-printable enclosure for TreeMinder compact PCB (39 x 30 x 1.6 mm)
// All dimensions in millimeters (mm).
//
// KiCad PCB coordinate mapping (treeminder.kicad_pcb, Edge.Cuts 100..139 x 100..130):
//   px(kx) = kx - 100.0   (0 .. 39.0, +X = right, USB-C J1 on left, Probe J2 on right)
//   py(ky) = 130.0 - ky   (0 .. 30.0, +Y = north/back, buttons SW1/SW2 at front, antenna at back)
//   Z      = height from print bed (0 = base bottom; PCB bottom at floor_t + under_pcb = 3.6 mm)
//
// Part selector: "base", "lid", "coupon", "assembly"
part = "assembly";

// --- Printer & Tolerance Parameters ---
nozzle_d      = 0.40;
layer_h       = 0.20;
$fn           = 48;
eps           = 0.05;   // Boolean overlap to prevent CGAL coplanar faces

// --- PCB Parameters (from treeminder.kicad_pcb) ---
pcb_kicad_x0  = 100.0;
pcb_kicad_y1  = 130.0;  // KiCad Y bottom edge -> py = 0
pcb_w         = 39.0;
pcb_d         = 30.0;
pcb_t         = 1.60;

// --- Case Envelope & Wall Parameters ---
pcb_clear     = 0.30;   // Per-side pocket clearance -> 39.6 x 30.6 mm pocket
wall_t        = 1.60;   // 4 x 0.4 mm perimeters (base outer 42.8 x 33.8 mm)
floor_t       = 1.60;   // 8 x 0.2 mm layers
under_pcb     = 2.00;   // Clearance below B.Cu for solder & THT tails
above_pcb     = 5.00;   // Internal clearance above F.Cu (clears U2 3.2mm & J1 3.26mm)
lid_roof_t    = 1.20;   // <= 1.2 mm over antenna keepout (6 x 0.2 mm layers)

base_wall_h   = 8.80;   // Base tray total height (Z=0..8.8, 3.6 mm above F.Cu)
rim_chamfer   = 0.40;   // Lead-in chamfer on top outer edge of base tray

lid_clear     = 0.30;   // Slip/friction skirt clearance per side (0.25-0.35 mm target)
lid_skirt_t   = 1.20;   // 3 x 0.4 mm perimeters (lid outer 45.8 x 36.8 mm)
lid_overlap   = 5.00;   // Vertical overlap of lid skirt over base wall (Z=3.8..8.8)

base_corner_r = 1.20;   // Outer fillet radius of base tray
holddown_gap  = 0.05;   // Nominal axial gap between hold-down boss and PCB top

// --- Derived Vertical Coordinates (Assembly Frame, Z=0 at base bottom) ---
pocket_w      = pcb_w + 2 * pcb_clear;                  // 39.6
pocket_d      = pcb_d + 2 * pcb_clear;                  // 30.6
base_w        = pocket_w + 2 * wall_t;                  // 42.8
base_d        = pocket_d + 2 * wall_t;                  // 33.8

lid_in_w      = base_w + 2 * lid_clear;                 // 43.4
lid_in_d      = base_d + 2 * lid_clear;                 // 34.4
lid_w         = lid_in_w + 2 * lid_skirt_t;             // 45.8
lid_d         = lid_in_d + 2 * lid_skirt_t;             // 36.8
lid_in_r      = base_corner_r + lid_clear;              // 1.5
lid_out_r     = lid_in_r + lid_skirt_t;                 // 2.7

z_pcb_bot     = floor_t + under_pcb;                    // 3.6
z_pcb_top     = z_pcb_bot + pcb_t;                      // 5.2
z_lid_in      = z_pcb_top + above_pcb;                  // 10.2
z_lid_top     = z_lid_in + lid_roof_t;                  // 11.4
z_skirt_bot   = base_wall_h - lid_overlap;              // 3.8
lid_total_h   = z_lid_top - z_skirt_bot;                // 7.6

// --- Coordinate Mapping Helpers (PCB local frame origin at px=0, py=0) ---
function px(kx) = kx - pcb_kicad_x0;
function py(ky) = pcb_kicad_y1 - ky;

// Offset from assembly origin (base outer bottom-left = (0,0)) to PCB (0,0)
pcb_ox = wall_t + pcb_clear;  // 1.9
pcb_oy = wall_t + pcb_clear;  // 1.9

// --- Feature Coordinates (in PCB local px, py) ---
// J1 USB-C (left edge, kx=103.2, ky=115.3)
usbc_py       = py(115.30);   // 14.70
usbc_w        = 10.0;         // Clears 8.94 mm shell + overhang
usbc_z0       = z_pcb_top - 0.20;
usbc_z1       = 9.80;         // 4.80 mm tall opening

// J2 Probe Header (right edge, kx=136.0, pins ky=111.5, 114.04, 116.58)
probe_py      = py(114.04);   // 15.96
probe_w       = 8.6;          // Clears 7.62 mm 3-pin body (py=11.66..20.26)
probe_z0      = z_pcb_top - 0.20;
probe_z1      = 10.00;        // 5.00 mm tall opening

// J2 Cable Strain-Relief Slot (south of J2, separated by 2.7 mm pillar)
strain_py     = 7.40;         // Spans py=5.80..9.00
strain_w      = 3.20;
strain_z0     = z_pcb_top + 0.40;
strain_z1     = 9.00;         // 3.40 mm tall slot

// SW1 RESET (kx=105.4, ky=127.3) & SW2 BOOT (kx=133.6, ky=127.3)
sw1_pos       = [px(105.40), py(127.30)]; // [5.4, 2.7]
sw2_pos       = [px(133.60), py(127.30)]; // [33.6, 2.7]
btn_hole_d    = 3.20;

// Lid Removal Notch (front/south wall, opposite antenna end)
notch_px      = pcb_w / 2;    // 19.5
notch_w       = 10.0;
notch_h       = 2.20;

// Antenna keepout (kx=108.5..128.5, ky=101.0..107.5 -> px=8.5..28.5, py=22.5..29.0)
ant_x0        = px(108.5);    // 8.5
ant_x1        = px(128.5);    // 28.5
ant_y0        = py(107.5);    // 22.5
ant_y1        = py(101.0);    // 29.0

// --- Corner Support Posts (Base, Z=floor_t..z_pcb_bot) & Hold-Down Bosses (Lid) ---
// Each post box is [px0, py0, px1, py1] in PCB local coordinates.
// Base posts anchor into the pocket wall (extending to -pcb_clear / +pcb_clear) for strength.
base_posts = [
    [-pcb_clear, 22.0, 2.6, pcb_d + pcb_clear],                   // TL (clear of J1 THT & ant)
    [35.8, 26.2, pcb_w + pcb_clear, pcb_d + pcb_clear],           // TR (clear of J2 & ant)
    [-pcb_clear, -pcb_clear, 2.6, 8.5],                           // BL (supports SW1, clear of J1)
    [33.4, -pcb_clear, pcb_w + pcb_clear, 9.5]                    // BR (supports SW2 & BR boss, clear of J2)
];

// Lid hold-down bosses press onto bare FR4 above the base support posts,
// avoiding all F.Cu component courtyards (C4, R3, C5, J1, R1, SW1, SW2, C3, J2, U2).
lid_bosses = [
    [0.3, 22.2, 2.5, 25.8],   // TL: kx=100.3..102.5, ky=104.2..107.8
    [36.2, 26.6, 38.7, 29.6], // TR: kx=136.2..138.7, ky=100.4..103.4
    [0.3, 5.2, 2.5, 8.4],     // BL: kx=100.3..102.5, ky=121.6..124.8
    [33.6, 5.4, 35.8, 8.8]    // BR: kx=133.6..135.8, ky=121.2..124.6 (leaves right wall channel for strain slot)
];

// --- Geometry Helpers ---
module rounded_rect_2d(w, d, r) {
    if (r <= 0) {
        square([w, d], center=false);
    } else {
        offset(r=r) offset(delta=-r) square([w, d], center=false);
    }
}

module rounded_box(w, d, h, r) {
    linear_extrude(height=h, convexity=4)
        rounded_rect_2d(w, d, r);
}

module pcb_box(px0, py0, px1, py1, z0, z1) {
    translate([pcb_ox + px0, pcb_oy + py0, z0])
        cube([px1 - px0, py1 - py0, z1 - z0]);
}

// --- Base Tray (Assembly frame, Z=0..base_wall_h) ---
module case_base_asm() {
    difference() {
        union() {
            // Outer shell up to chamfer start
            rounded_box(base_w, base_d, base_wall_h - rim_chamfer + eps, base_corner_r);
            // Top rim 45-deg lead-in chamfer (support-free)
            hull() {
                translate([0, 0, base_wall_h - rim_chamfer])
                    rounded_box(base_w, base_d, 0.05, base_corner_r);
                translate([rim_chamfer, rim_chamfer, base_wall_h - 0.05])
                    rounded_box(base_w - 2 * rim_chamfer, base_d - 2 * rim_chamfer, 0.05, max(0.2, base_corner_r - rim_chamfer));
            }
        }

        // Main PCB pocket
        translate([wall_t, wall_t, floor_t])
            cube([pocket_w, pocket_d, base_wall_h - floor_t + eps]);

        // USB-C J1 left U-slot
        translate([-eps, pcb_oy + usbc_py - usbc_w / 2, usbc_z0])
            cube([wall_t + 2 * eps, usbc_w, base_wall_h - usbc_z0 + eps]);

        // Probe J2 right U-slot
        translate([base_w - wall_t - eps, pcb_oy + probe_py - probe_w / 2, probe_z0])
            cube([wall_t + 2 * eps, probe_w, base_wall_h - probe_z0 + eps]);

        // Probe cable strain-relief U-slot
        translate([base_w - wall_t - eps, pcb_oy + strain_py - strain_w / 2, strain_z0])
            cube([wall_t + 2 * eps, strain_w, base_wall_h - strain_z0 + eps]);
    }

    // 4 bottom support posts (Z=floor_t..z_pcb_bot, overlapping floor by eps)
    for (p = base_posts) {
        pcb_box(p[0], p[1], p[2], p[3], floor_t - eps, z_pcb_bot);
    }
}

// --- Lid (Assembly frame, outer XY shifted by -(lid_clear + lid_skirt_t) relative to base) ---
module case_lid_asm() {
    lid_ox = -(lid_clear + lid_skirt_t);
    lid_oy = -(lid_clear + lid_skirt_t);

    difference() {
        // Outer lid shell
        translate([lid_ox, lid_oy, z_skirt_bot])
            rounded_box(lid_w, lid_d, lid_total_h, lid_out_r);

        // Inner cavity (skirt clearance around base)
        translate([lid_ox + lid_skirt_t, lid_oy + lid_skirt_t, z_skirt_bot - eps])
            rounded_box(lid_in_w, lid_in_d, z_lid_in - z_skirt_bot + eps, lid_in_r);

        // USB-C J1 skirt U-notch (left wall)
        translate([lid_ox - eps, pcb_oy + usbc_py - usbc_w / 2, z_skirt_bot - eps])
            cube([lid_skirt_t + 2 * eps, usbc_w, usbc_z1 - z_skirt_bot + eps]);

        // Probe J2 skirt U-notch (right wall)
        translate([lid_ox + lid_in_w + lid_skirt_t - eps, pcb_oy + probe_py - probe_w / 2, z_skirt_bot - eps])
            cube([lid_skirt_t + 2 * eps, probe_w, probe_z1 - z_skirt_bot + eps]);

        // Probe cable strain-relief skirt notch (right wall)
        translate([lid_ox + lid_in_w + lid_skirt_t - eps, pcb_oy + strain_py - strain_w / 2, z_skirt_bot - eps])
            cube([lid_skirt_t + 2 * eps, strain_w, strain_z1 - z_skirt_bot + eps]);

        // SW1 RESET & SW2 BOOT access holes
        for (pos = [sw1_pos, sw2_pos]) {
            translate([pcb_ox + pos[0], pcb_oy + pos[1], z_lid_in - eps])
                cylinder(d=btn_hole_d, h=lid_roof_t + 2 * eps);
        }

        // Front thumbnail removal notch (south skirt rim, away from antenna end)
        translate([pcb_ox + notch_px - notch_w / 2, lid_oy - eps, z_skirt_bot - eps])
            cube([notch_w, lid_skirt_t + 2 * eps, notch_h + eps]);
    }

    // 4 hold-down bosses pressing onto bare FR4 corners
    for (b = lid_bosses) {
        pcb_box(b[0], b[1], b[2], b[3], z_pcb_top + holddown_gap, z_lid_in + eps);
    }
}

// --- Printable Part Wrappers (each with z_min = 0, x_min = 0, y_min = 0) ---
module base_print() {
    case_base_asm();
}

module lid_print() {
    // Flip 180 deg around X so roof sits flat on print bed (z=0), skirt & bosses grow upward (+Z)
    lid_ox = -(lid_clear + lid_skirt_t);
    lid_oy = -(lid_clear + lid_skirt_t);
    translate([-lid_ox, lid_d + lid_oy, z_lid_top])
        rotate([180, 0, 0])
            case_lid_asm();
}

// --- Single-Piece Fit Coupon (connected components = 1, z_min = 0, no overhangs) ---
// Tests:
//   1. Exact 39.6 mm PCB pocket width & 2.0 mm support ledges
//   2. USB-C J1 (10.0 mm) & Probe J2 (8.6 mm) wall slots + 0.475 mm USB-C overhang
//   3. 3.2 mm tactile switch hole diameter on front flange
//   4. 3.2 mm strain-relief test slot + 14.6 mm lid-clearance gauge channel (matches 14.0 mm tab + 2*lid_clear)
module fit_coupon_print() {
    slice_y0 = 9.0;    // Captures both J1 (py=9.7..19.7) and J2 (py=11.66..20.26)
    slice_y1 = 21.6;
    slice_d  = slice_y1 - slice_y0; // 12.6 mm tray slice
    tab_d    = 8.0;                 // Front gauge flange attached to tray slice
    gauge_in_w = slice_d + 2 * lid_clear; // Matches slice_d with 2*lid_clear if 2 coupons are mated

    union() {
        // Unified floor plate (Z=0..floor_t) with 3.2 mm button test hole & strain-relief slot
        difference() {
            cube([base_w, tab_d + slice_d, floor_t]);
            // 3.2 mm button hole test (matches SW1/SW2)
            translate([7.0, tab_d / 2, -eps])
                cylinder(d=btn_hole_d, h=floor_t + 2 * eps);
            // 3.2 mm cable strain-relief slot test
            translate([14.0, -eps, -eps])
                cube([strain_w, tab_d / 2 + eps, floor_t + 2 * eps]);
        }

        // Tray middle slice walls & ledges rising from floor (y = tab_d .. tab_d + slice_d)
        translate([0, tab_d, floor_t - eps]) {
            difference() {
                cube([base_w, slice_d, base_wall_h - floor_t + eps]);
                translate([wall_t, -eps, eps])
                    cube([pocket_w, slice_d + 2 * eps, base_wall_h - floor_t + eps]);
                // Left USB-C slot
                translate([-eps, usbc_py - slice_y0 - usbc_w / 2, usbc_z0 - floor_t + eps])
                    cube([wall_t + 2 * eps, usbc_w, base_wall_h - usbc_z0 + eps]);
                // Right J2 slot
                translate([base_w - wall_t - eps, probe_py - slice_y0 - probe_w / 2, probe_z0 - floor_t + eps])
                    cube([wall_t + 2 * eps, probe_w, base_wall_h - probe_z0 + eps]);
            }
            // PCB rest ledges inside slice
            translate([wall_t - eps, 0, 0])
                cube([2.6 + pcb_clear + eps, slice_d, under_pcb + eps]);
            translate([base_w - wall_t - (2.6 + pcb_clear), 0, 0])
                cube([2.6 + pcb_clear + eps, slice_d, under_pcb + eps]);
        }

        // Lid-clearance gauge U-channel on front flange (inboard from x=base_w and y=tab_d to avoid coplanar slivers)
        translate([24.0, 0.5, floor_t - eps]) {
            difference() {
                cube([gauge_in_w + 2 * lid_skirt_t, tab_d - 1.0, 4.0 + eps]);
                translate([lid_skirt_t, -eps, eps])
                    cube([gauge_in_w, tab_d - 1.0 + 2 * eps, 4.0 + eps]);
            }
        }
    }
}

// --- Reference PCB & Actual Component Keepouts (for visualization only) ---
module pcb_and_keepouts_asm() {
    // PCB substrate (green FR4)
    color([0.08, 0.45, 0.18])
        pcb_box(0, 0, pcb_w, pcb_d, z_pcb_bot, z_pcb_bot + pcb_t);

    // Antenna keepout volume (translucent amber, kx=108.5..128.5, ky=101.0..107.5)
    color([1.0, 0.65, 0.0, 0.35])
        pcb_box(ant_x0, ant_y0, ant_x1, ant_y1, z_pcb_top, z_pcb_top + 3.2);

    // U2 ESP32-C3-WROOM-02 body (kx=109.5..127.5, ky=101.5..121.5, h=3.2mm)
    color([0.75, 0.78, 0.80])
        pcb_box(px(109.5), py(121.5), px(127.5), py(107.5), z_pcb_top, z_pcb_top + 3.2);
    color([0.12, 0.12, 0.14])
        pcb_box(px(109.5), py(107.5), px(127.5), py(101.5), z_pcb_top, z_pcb_top + 0.8);

    // J1 USB-C receptacle (includes 0.475 mm left overhang to kx=99.525)
    color([0.70, 0.72, 0.75])
        pcb_box(px(99.525), py(119.77), px(106.88), py(110.83), z_pcb_top, z_pcb_top + 3.26);

    // J2 3-pin header insulator + right-angle / trimmed pin reference
    color([0.15, 0.15, 0.18])
        pcb_box(px(134.73), py(117.85), px(137.27), py(110.23), z_pcb_top, z_pcb_top + 2.54);

    // SW1 & SW2 tactile switches (h=2.5 mm)
    for (kx_sw = [105.4, 133.6]) {
        color([0.82, 0.82, 0.84])
            pcb_box(px(kx_sw - 3.05), py(129.15), px(kx_sw + 3.05), py(125.45), z_pcb_top, z_pcb_top + 1.5);
        color([0.2, 0.2, 0.2])
            pcb_box(px(kx_sw - 1.35), py(127.95), px(kx_sw + 1.35), py(126.65), z_pcb_top + 1.5, z_pcb_top + 2.5);
    }

    // C4, C5, R3, U1, U3, C1-C3, R1-R5 keepout envelopes
    color([0.65, 0.45, 0.25]) {
        pcb_box(px(103.7), py(102.9), px(105.3), py(102.1), z_pcb_top, z_pcb_top + 0.9); // C4
        pcb_box(px(105.5), py(108.75), px(106.5), py(108.25), z_pcb_top, z_pcb_top + 0.6); // C5
        pcb_box(px(105.73), py(106.73), px(106.27), py(105.67), z_pcb_top, z_pcb_top + 0.5); // R3
        pcb_box(px(112.7), py(128.45), px(114.3), py(125.55), z_pcb_top, z_pcb_top + 1.2); // U3
        pcb_box(px(121.7), py(128.75), px(123.3), py(125.85), z_pcb_top, z_pcb_top + 1.2); // U1
    }
}

// --- Dispatch ---
if (part == "base") {
    base_print();
} else if (part == "lid") {
    lid_print();
} else if (part == "coupon") {
    fit_coupon_print();
} else if (part == "pcb_keepouts") {
    pcb_and_keepouts_asm();
} else {
    color([0.22, 0.48, 0.72]) case_base_asm();
    pcb_and_keepouts_asm();
    translate([0, 0, 12.0])
        color([0.85, 0.88, 0.90, 0.85]) case_lid_asm();
}
