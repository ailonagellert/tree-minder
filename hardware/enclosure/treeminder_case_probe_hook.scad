// Parametric 3D-printable enclosure for TreeMinder PCB (39 x 30 x 1.6 mm)
// WITH integrated front/bottom Capacitive Soil Moisture Sensor v2.0 head compartment
// AND rear (+Y) tree-stand basin rim hook/saddle
// All dimensions in millimeters (mm). No external paths or dependencies.
//
// KiCad PCB coordinate mapping (treeminder.kicad_pcb, Edge.Cuts 100..139 x 100..130):
//   px(kx) = kx - 100.0   (0 .. 39.0, +X = right, USB-C J1 on left, Probe J2 on right)
//   py(ky) = 130.0 - ky   (0 .. 30.0, +Y = north/back, buttons SW1/SW2 at front, antenna at back)
//   Z      = height from print bed (0 = base bottom; main PCB bottom at 3.6 mm; probe PCB at 2.0 mm)
//
// Print coordinate mapping (base_print):
//   X_print = X_asm       (0 .. 56.40; main tray 0..42.80, hook rim slot 44.30..52.80, lip 52.80..56.40)
//   Y_print = Y_asm + 41.6 (0 .. 81.30; drop-leg 0..41.6, main tray 41.6..75.4, hook 65.6..81.3)
//   Z_print = Z_asm       (0 .. 12.80)
//
// Part selector: "base", "lid", "coupon", "pcb_keepouts", "probe_ref", "assembly"
part = "assembly";

// --- Printer & Tolerance Parameters ---
nozzle_d      = 0.40;
layer_h       = 0.20;
$fn           = 48;
eps           = 0.05;   // Boolean overlap to prevent CGAL coplanar faces

// --- Main PCB Parameters (from treeminder.kicad_pcb) ---
pcb_kicad_x0  = 100.0;
pcb_kicad_y1  = 130.0;  // KiCad Y bottom edge -> py = 0
pcb_w         = 39.0;
pcb_d         = 30.0;
pcb_t         = 1.60;

// --- Main Case Envelope & Wall Parameters ---
pcb_clear     = 0.30;   // Per-side pocket clearance -> 39.6 x 30.6 mm pocket
wall_t        = 1.60;   // 4 x 0.4 mm perimeters (main tray outer 42.8 x 33.8 mm)
floor_t       = 1.60;   // 8 x 0.2 mm layers
under_pcb     = 2.00;   // Clearance below B.Cu for solder & THT tails
above_pcb     = 10.00;  // Internal clearance above F.Cu (clears U2, J1, J2 vertical header pins, & 11.6 mm probe bay headroom)
lid_roof_t    = 1.20;   // <= 1.2 mm over antenna keepout (6 x 0.2 mm layers)

base_wall_h   = 12.80;  // Base tray total wall height (Z=0..12.8)
rim_chamfer   = 0.40;   // 45-deg stepped lead-in chamfer on top outer rim of base tray

lid_clear     = 0.30;   // Slip/friction skirt clearance per side
lid_skirt_t   = 1.20;   // 3 x 0.4 mm perimeters
lid_overlap   = 9.80;   // Vertical overlap of lid skirt over base wall (Z=3.0..12.8)

base_corner_r = 1.20;   // Outer fillet radius of base tray
holddown_gap  = 0.05;   // Nominal axial gap between hold-down boss and PCB top

// --- Probe-Head Compartment & Blade-Exit Parameters (Capacitive Soil Moisture Sensor v2.0) ---
// Assumed from existing prototype CAD/photos (not measured on physical sensor in hand):
probe_pcb_w      = 23.00;  // Top PCB width ~22.5-23.0 mm
probe_pcb_t      = 1.60;   // Sensor FR4 thickness
probe_bay_w      = 23.60;  // Clear internal width between side guides at top PCB
probe_elec_len   = 22.00;  // Clears ~21 mm electronics portion past "Soil Sensor v2.0" silkscreen
probe_curl_len   = 16.00;  // Wire-curl bay length between probe PCB & main PCB partition
probe_rail_w     = 1.30;   // Side rail width -> 21.00 mm clear span under probe PCB
probe_rail_h     = 0.40;   // Lifts probe PCB to Z=2.0..3.6 mm (centered in 2.50 mm blade slot)
probe_stop_w     = 4.00;   // Rear (+Y) axial insertion-force backstop tabs at Z=1.6..3.6
probe_stop_d     = 1.20;   // Thickness of rear backstop tabs

blade_slot_w     = 22.90;  // Target narrow bottom blade slot width (~0.45 mm/side margin)
blade_slot_h     = 2.50;   // Target narrow bottom blade slot thickness (Z=1.6..4.1)
blade_collar_t   = 3.60;   // Reinforced front (-Y) collar length for blade-exit strain relief
leg_wall_t       = 1.60;   // Drop-leg side wall thickness (4 x 0.4 mm perimeters)
tongue_clear     = 0.15;   // Clearance around lid's slot-closing strain-relief tongue

// --- Internal Cable Path & Partition Parameters ---
cable_pass_w     = 5.00;   // Right-side saddle width in partition wall (px=34.3..39.3)
cable_pass_z0    = 6.20;   // Partition wall retains main PCB up to Z=6.2, open above for wires

// --- Tree-Stand Basin Rim Hook / U-Saddle Parameters (derived from v8 cradle lip) ---
// Mount orientation: hook at the FRONT rim edge, case body OUTSIDE the stand,
// probe blade hanging DOWN/inside. The previous rear hook hung the case in water.
// Assumed tree-stand basin rim: ~6.50 mm nominal thickness (from v8 prototype NOTES.md)
rim_nom_t        = 6.50;   // Nominal basin rim thickness (assumed)
hook_slot_w      = 8.50;   // Open U-saddle slot width (+2.00 mm print & rim lip clearance)
hook_wall_t      = 3.60;   // Outer drop-lip wall thickness (9 x 0.4 mm perimeters; v8 was 3.50 mm)
hook_bridge_t    = 4.00;   // Top bridge thickness along +Y (10 x 0.4 mm perimeters)
hook_neck_x0     = 31.20;  // Neck X-start (> ant_x1_asm = 30.40, clears antenna keepout X-band)
hook_neck_x1     = 41.60;  // Neck X-end (= base_w - base_corner_r, flush on flat back wall)
hook_neck_z1     = 2.60;   // Neck Z-height (0.40 mm clear below lid z_skirt_bot = 3.00)
hook_lid_gap     = 0.40;   // Y-clearance from case front edge to hook bridge
hook_lip_y0      = -11.70; // Outer lip bottom Y_asm, toward water side
hook_fillet_r    = 1.00;   // Outer corner fillet radius (matches v8 CRADLE_FILLET_R = 1.00)
hook_chamfer_x   = 1.20;   // Mouth lead-in chamfer X flare at tip (flares slot to 9.70 mm)
hook_chamfer_y   = 1.50;   // Mouth lead-in chamfer Y length (support-free in XY)
hook_rib_protrude= 0.80;   // Internal alignment rib depth into slot (7.70 mm min throat >= 6.5 mm)
hook_rib_w       = 2.40;   // Alignment rib Y-span (0.80 mm flat crest + 0.80 mm 45-deg flanks)
hook_rib_yc      = -7.20;  // Alignment rib Y-center along drop-lip
hook_corner_gusset = 0.80; // Inner roof-to-lip 45-deg stress relief fillet

// --- Derived Coordinates (Assembly Frame, Z=0 at base bottom, main tray outer corner at (0,0)) ---
pocket_w      = pcb_w + 2 * pcb_clear;                  // 39.6
pocket_d      = pcb_d + 2 * pcb_clear;                  // 30.6
base_w        = pocket_w + 2 * wall_t;                  // 42.8
base_d        = pocket_d + 2 * wall_t;                  // 33.8

z_pcb_bot     = floor_t + under_pcb;                    // 3.6
z_pcb_top     = z_pcb_bot + pcb_t;                      // 5.2
z_lid_in      = z_pcb_top + above_pcb;                  // 15.2
z_lid_top     = z_lid_in + lid_roof_t;                  // 16.4
z_skirt_bot   = base_wall_h - lid_overlap;              // 3.0
lid_total_h   = z_lid_top - z_skirt_bot;                // 13.4

z_probe_bot   = floor_t + probe_rail_h;                 // 2.0
z_probe_top   = z_probe_bot + probe_pcb_t;              // 3.6
z_slot_top    = floor_t + blade_slot_h;                 // 4.1

leg_cx        = base_w / 2;                             // 21.4 (centered on main tray)
leg_w         = probe_bay_w + 2 * leg_wall_t;           // 26.8
leg_x0        = leg_cx - leg_w / 2;                     // 8.0
leg_x1        = leg_cx + leg_w / 2;                     // 34.8
bay_x0        = leg_cx - probe_bay_w / 2;               // 9.6
bay_x1        = leg_cx + probe_bay_w / 2;               // 33.2

y_curl_top    = 0.0;                                    // South face of partition wall
y_probe_top   = -probe_curl_len;                        // -16.0 (probe PCB +Y edge)
y_probe_bot   = y_probe_top - probe_elec_len;           // -38.0 (inside face of blade collar)
y_leg_front   = y_probe_bot - blade_collar_t;           // -41.6 (frontmost face of base)
total_base_d  = base_d - y_leg_front;                   // 75.4

lid_margin    = lid_clear + lid_skirt_t;                // 1.5
lid_total_w   = base_w + 2 * lid_margin;                // 45.8
lid_total_d   = total_base_d + 2 * lid_margin;          // 78.4

// Derived hook coordinates (Assembly frame)
hook_slot_x0  = base_w + lid_margin;                    // 44.30 (aligned with lid outer right wall)
hook_slot_x1  = hook_slot_x0 + hook_slot_w;             // 52.80
hook_outer_x1 = hook_slot_x1 + hook_wall_t;             // 56.40
hook_y_in     = 0.00 + hook_lid_gap;                    // 0.40 (front rim edge of main tray)
hook_y_out    = hook_y_in + hook_bridge_t;              // 4.40

// --- Coordinate Mapping Helpers (Main PCB local frame origin at px=0, py=0) ---
function px(kx) = kx - pcb_kicad_x0;
function py(ky) = pcb_kicad_y1 - ky;

pcb_ox = wall_t + pcb_clear;  // 1.9
pcb_oy = wall_t + pcb_clear;  // 1.9

// --- Main PCB Feature Coordinates (in PCB local px, py) ---
// J1 USB-C (left edge, kx=103.2, ky=115.3)
usbc_py       = py(115.30);   // 14.70
usbc_w        = 10.0;
usbc_z0       = z_pcb_top - 0.20;   // 5.0
usbc_z1       = 9.80;

// J2 Probe Header (right edge, kx=136.0, pins ky=111.5, 114.04, 116.58)
probe_py      = py(114.04);   // 15.96
probe_w       = 8.6;
probe_z0      = z_pcb_top - 0.20;   // 5.0
probe_z1      = 10.00;

// J2 External Cable Strain-Relief Slot (south of J2)
strain_py     = 7.40;
strain_w      = 3.20;
strain_z0     = z_pcb_top + 0.40;   // 5.6
strain_z1     = 9.00;

// SW1 RESET (kx=105.4, ky=127.3) & SW2 BOOT (kx=133.6, ky=127.3)
sw1_pos       = [px(105.40), py(127.30)]; // [5.4, 2.7]
sw2_pos       = [px(133.60), py(127.30)]; // [33.6, 2.7]
btn_hole_d    = 3.20;
btn_boss_od   = 5.20;
btn_boss_z0   = 8.20;         // Guide sleeve stops 0.5 mm above 7.7 mm switch actuator

// Lid Removal Notches (symmetric on drop-leg left & right walls, away from antenna)
leg_notch_y   = (y_probe_top + y_probe_bot) / 2; // -27.0
leg_notch_w   = 8.00;
leg_notch_h   = 2.00;

// Antenna keepout (kx=108.5..128.5, ky=101.0..107.5 -> px=8.5..28.5, py=22.5..29.0)
ant_x0        = px(108.5);    // 8.5
ant_x1        = px(128.5);    // 28.5
ant_y0        = py(107.5);    // 22.5
ant_y1        = py(101.0);    // 29.0

// --- Corner Support Posts (Base, Z=floor_t..z_pcb_bot) & Hold-Down Bosses (Lid) ---
base_posts = [
    [-pcb_clear, 22.0, 2.6, pcb_d + pcb_clear],                   // TL
    [35.8, 26.2, pcb_w + pcb_clear, pcb_d + pcb_clear],           // TR
    [-pcb_clear, -pcb_clear, 2.6, 8.5],                           // BL
    [33.4, -pcb_clear, pcb_w + pcb_clear, 9.5]                    // BR
];

lid_bosses = [
    [0.3, 22.2, 2.5, 25.8],   // TL
    [36.2, 26.6, 38.7, 29.6], // TR
    [0.3, 5.2, 2.5, 8.4],     // BL
    [33.6, 5.4, 35.8, 8.8]    // BR (leaves px=35.8..39.3 right wall wire channel)
];

// --- 2D Footprint Helpers ---
module base_raw_poly_2d() {
    // Unified main tray + flared wire-curl shoulder + drop-leg outer polygon
    polygon(points = [
        [leg_x0, y_leg_front],
        [leg_x1, y_leg_front],
        [leg_x1, y_probe_top],
        [base_w, 0.0],
        [base_w, base_d],
        [0.0,    base_d],
        [0.0,    0.0],
        [leg_x0, y_probe_top]
    ]);
}

module base_profile_2d() {
    // Smooth convex corners to base_corner_r and concave neck corners slightly
    offset(r = base_corner_r)
        offset(delta = -base_corner_r)
            base_raw_poly_2d();
}

module hook_body_raw_2d(x0, x_slot_in, x_out, y_in, y_out, y_tip) {
    // Open U-saddle hook in X-Y plane: bridge along +Y, drop-lip along -Y with mouth lead-in chamfer
    polygon(points = [
        [x0,                          y_in],
        [x0,                          y_out],
        [x_out,                       y_out],
        [x_out,                       y_tip],
        [x_slot_in + hook_chamfer_x,  y_tip],
        [x_slot_in,                   y_tip + hook_chamfer_y],
        [x_slot_in,                   y_in - hook_corner_gusset],
        [x_slot_in - hook_corner_gusset, y_in]
    ]);
}

module hook_profile_2d(x0, x_slot_in, x_out, y_in, y_out, y_tip, rib_yc) {
    // Rounded outer U-hook + crisp chamfered internal alignment rib
    rib_half = hook_rib_w / 2;
    rib_flat = rib_half - hook_rib_protrude; // 45-deg flanks
    union() {
        offset(r = hook_fillet_r)
            offset(delta = -hook_fillet_r)
                hook_body_raw_2d(x0, x_slot_in, x_out, y_in, y_out, y_tip);

        // Internal alignment rib/peg on inner face of drop-lip
        polygon(points = [
            [x_slot_in + eps,              rib_yc - rib_half],
            [x_slot_in - hook_rib_protrude, rib_yc - rib_flat],
            [x_slot_in - hook_rib_protrude, rib_yc + rib_flat],
            [x_slot_in + eps,              rib_yc + rib_half]
        ]);
    }
}

module extruded_hook_3d(x0, x_slot_in, x_out, y_in, y_out, y_tip, rib_yc, h_total) {
    // Full-height extrusion with 2-layer stepped top rim chamfer matching base tray
    union() {
        linear_extrude(height = h_total - rim_chamfer + eps, convexity = 6)
            hook_profile_2d(x0, x_slot_in, x_out, y_in, y_out, y_tip, rib_yc);
        translate([0, 0, h_total - rim_chamfer])
            linear_extrude(height = layer_h + eps, convexity = 6)
                offset(delta = -layer_h)
                    hook_profile_2d(x0, x_slot_in, x_out, y_in, y_out, y_tip, rib_yc);
        translate([0, 0, h_total - layer_h])
            linear_extrude(height = layer_h, convexity = 6)
                offset(delta = -rim_chamfer)
                    hook_profile_2d(x0, x_slot_in, x_out, y_in, y_out, y_tip, rib_yc);
    }
}

module inner_pocket_poly_2d() {
    // Combined interior cavity for wire-curl bay + probe bay (subtracted above floor_t)
    union() {
        // Probe-head pocket (23.60 mm clear)
        translate([bay_x0, y_probe_bot])
            square([probe_bay_w, probe_elec_len + eps]);
        // Flared wire-curl bay opening smoothly into the main tray right-side wire channel
        polygon(points = [
            [bay_x0, y_probe_top],
            [bay_x1, y_probe_top],
            [base_w - wall_t, 0.0 + eps],
            [wall_t, 0.0 + eps]
        ]);
    }
}

module pcb_box(px0, py0, px1, py1, z0, z1) {
    translate([pcb_ox + px0, pcb_oy + py0, z0])
        cube([px1 - px0, py1 - py0, z1 - z0]);
}

// --- Base Tray + Integrated Drop-Leg + Back Rim Hook (Assembly frame) ---
module case_base_asm() {
    difference() {
        // Outer shell with 2-layer stepped 45-deg top rim lead-in chamfer (support-free)
        union() {
            linear_extrude(height = base_wall_h - rim_chamfer + eps, convexity = 6)
                base_profile_2d();
            translate([0, 0, base_wall_h - rim_chamfer])
                linear_extrude(height = layer_h + eps, convexity = 6)
                    offset(delta = -layer_h) base_profile_2d();
            translate([0, 0, base_wall_h - layer_h])
                linear_extrude(height = layer_h, convexity = 6)
                    offset(delta = -rim_chamfer) base_profile_2d();
        }

        // Main PCB pocket (39.6 x 30.6 mm)
        translate([wall_t, wall_t, floor_t])
            cube([pocket_w, pocket_d, base_wall_h - floor_t + eps]);

        // Probe-head compartment & wire-curl bay cavity
        translate([0, 0, floor_t])
            linear_extrude(height = base_wall_h - floor_t + eps, convexity = 6)
                inner_pocket_poly_2d();

        // Partition wall cable pass-through saddle (right side, px=34.3..39.3, Z=6.2..12.8)
        translate([pcb_ox + pcb_w + pcb_clear - cable_pass_w, -eps, cable_pass_z0])
            cube([cable_pass_w + eps, wall_t + 2 * eps, base_wall_h - cable_pass_z0 + eps]);

        // Blade exit U-slot through front (-Y) collar (22.90 mm wide, open above Z=1.60)
        translate([leg_cx - blade_slot_w / 2, y_leg_front - eps, floor_t])
            cube([blade_slot_w, blade_collar_t + 2 * eps, base_wall_h - floor_t + eps]);

        // USB-C J1 left U-slot
        translate([-eps, pcb_oy + usbc_py - usbc_w / 2, usbc_z0])
            cube([wall_t + 2 * eps, usbc_w, base_wall_h - usbc_z0 + eps]);

        // Probe J2 right U-slot (preserved from main tray)
        translate([base_w - wall_t - eps, pcb_oy + probe_py - probe_w / 2, probe_z0])
            cube([wall_t + 2 * eps, probe_w, base_wall_h - probe_z0 + eps]);

        // External cable strain-relief U-slot (preserved from main tray)
        translate([base_w - wall_t - eps, pcb_oy + strain_py - strain_w / 2, strain_z0])
            cube([wall_t + 2 * eps, strain_w, base_wall_h - strain_z0 + eps]);
    }

    // 4 main PCB corner support posts (Z=floor_t..z_pcb_bot)
    for (p = base_posts) {
        pcb_box(p[0], p[1], p[2], p[3], floor_t - eps, z_pcb_bot);
    }

    // Probe-head side guide rails (Z=floor_t..z_probe_bot, 21.00 mm clear underneath)
    translate([bay_x0 - eps, y_probe_bot - eps, floor_t - eps])
        cube([probe_rail_w + eps, probe_elec_len + 2 * eps, probe_rail_h + eps]);
    translate([bay_x1 - probe_rail_w, y_probe_bot - eps, floor_t - eps])
        cube([probe_rail_w + eps, probe_elec_len + 2 * eps, probe_rail_h + eps]);

    // Probe-head rear (+Y) axial insertion backstop tabs (Z=floor_t..z_probe_top, clear of center JST)
    translate([bay_x0 - eps, y_probe_top - eps, floor_t - eps])
        cube([probe_stop_w + eps, probe_stop_d + eps, z_probe_top - floor_t + eps]);
    translate([bay_x1 - probe_stop_w, y_probe_top - eps, floor_t - eps])
        cube([probe_stop_w + eps, probe_stop_d + eps, z_probe_top - floor_t + eps]);

    // Front rim-edge tree-stand hook (case body OUTSIDE, blade INSIDE water):
    // 1) Under-skirt neck (Z=0..2.60) clearing lid skirt (z_skirt_bot=3.00) and antenna keepout (X>30.4)
    hook_neck_y0 = hook_y_in - 2.60;
    translate([hook_neck_x0, hook_neck_y0, 0])
        cube([hook_neck_x1 - hook_neck_x0, (hook_y_in - hook_neck_y0) + hook_fillet_r + 0.10, hook_neck_z1]);

    // 2) Full-height U-saddle hook at the front rim edge, lip toward water side
    extruded_hook_3d(
        hook_neck_x0, hook_slot_x1, hook_outer_x1,
        hook_y_in, hook_y_out, hook_lip_y0,
        hook_rib_yc, base_wall_h
    );
}

// --- Removable Slip-Fit Lid (Assembly frame, unchanged fit around base + clears hook) ---
module case_lid_asm() {
    tongue_w = blade_slot_w - 2 * tongue_clear;
    tongue_y0 = y_leg_front - lid_clear - eps;
    tongue_y1 = y_probe_bot + tongue_clear;
    probe_hold_z0 = z_probe_top + 0.20; // 3.80 mm

    difference() {
        union() {
            // Outer shell minus inner cavity & skirt notches
            difference() {
                translate([0, 0, z_skirt_bot])
                    linear_extrude(height = lid_total_h, convexity = 6)
                        offset(r = lid_margin) base_profile_2d();

                // Inner lid cavity (uniform 1.2 mm roof, 0.30 mm skirt clearance)
                translate([0, 0, z_skirt_bot - eps])
                    linear_extrude(height = z_lid_in - z_skirt_bot + eps, convexity = 6)
                        offset(r = lid_clear) base_profile_2d();

                // USB-C J1 skirt U-notch (left wall)
                translate([-lid_margin - eps, pcb_oy + usbc_py - usbc_w / 2, z_skirt_bot - eps])
                    cube([lid_skirt_t + 2 * eps, usbc_w, usbc_z1 - z_skirt_bot + eps]);

                // Probe J2 skirt U-notch (right wall)
                translate([base_w + lid_clear - eps, pcb_oy + probe_py - probe_w / 2, z_skirt_bot - eps])
                    cube([lid_skirt_t + 2 * eps, probe_w, probe_z1 - z_skirt_bot + eps]);

                // Cable strain-relief skirt U-notch (right wall)
                translate([base_w + lid_clear - eps, pcb_oy + strain_py - strain_w / 2, z_skirt_bot - eps])
                    cube([lid_skirt_t + 2 * eps, strain_w, strain_z1 - z_skirt_bot + eps]);

                // Blade-exit U-notch in front (-Y) skirt wall (closes slot at Z = z_slot_top = 4.10 mm)
                translate([leg_cx - blade_slot_w / 2, y_leg_front - lid_margin - eps, z_skirt_bot - eps])
                    cube([blade_slot_w, lid_skirt_t + 2 * eps, z_slot_top - z_skirt_bot + eps]);

                // Symmetric drop-leg thumbnail removal notches (left & right walls, away from antenna)
                translate([leg_x0 - lid_margin - eps, leg_notch_y - leg_notch_w / 2, z_skirt_bot - eps])
                    cube([lid_skirt_t + 2 * eps, leg_notch_w, leg_notch_h + eps]);
                translate([leg_x1 + lid_clear - eps, leg_notch_y - leg_notch_w / 2, z_skirt_bot - eps])
                    cube([lid_skirt_t + 2 * eps, leg_notch_w, leg_notch_h + eps]);
            }

            // Internal stylus guide sleeves under SW1 & SW2 (solid cylinders, bored below)
            for (pos = [sw1_pos, sw2_pos]) {
                translate([pcb_ox + pos[0], pcb_oy + pos[1], btn_boss_z0])
                    cylinder(d = btn_boss_od, h = z_lid_in - btn_boss_z0 + eps);
            }

            // 4 main PCB hold-down bosses pressing onto bare FR4 corners
            for (b = lid_bosses) {
                pcb_box(b[0], b[1], b[2], b[3], z_pcb_top + holddown_gap, z_lid_in + eps);
            }

            // Integrated blade-exit closing tongue / strain-relief clamp inside collar U-slot (Z=4.10..15.20)
            translate([leg_cx - tongue_w / 2, tongue_y0, z_slot_top])
                cube([tongue_w, tongue_y1 - tongue_y0, z_lid_in - z_slot_top + eps]);

            // Front probe-head edge hold-down ribs (outer 1.4 mm margins near silkscreen line)
            translate([bay_x0 + 0.15, y_probe_bot + 0.25, probe_hold_z0])
                cube([1.40, 2.50, z_lid_in - probe_hold_z0 + eps]);
            translate([bay_x1 - 1.55, y_probe_bot + 0.25, probe_hold_z0])
                cube([1.40, 2.50, z_lid_in - probe_hold_z0 + eps]);
        }

        // Bore SW1 RESET & SW2 BOOT access holes cleanly through both roof and guide sleeves
        for (pos = [sw1_pos, sw2_pos]) {
            translate([pcb_ox + pos[0], pcb_oy + pos[1], btn_boss_z0 - eps])
                cylinder(d = btn_hole_d, h = z_lid_top - btn_boss_z0 + 2 * eps);
        }
    }
}

// --- Printable Part Wrappers (each translated so x_min=0, y_min=0, z_min=0) ---
module base_print() {
    translate([0, -y_leg_front, 0])
        case_base_asm();
}

module lid_print() {
    // Flip 180 deg around X so flat lid roof sits on build plate (Z=0)
    translate([lid_margin, base_d + lid_margin, z_lid_top])
        rotate([180, 0, 0])
            case_lid_asm();
}

// --- Single-Piece Fit Coupon (connected components = 1, z_min = 0, support-free) ---
// Tests in one fast print:
//   1. Main PCB 39.6 mm pocket width, 2.0 mm ledges, USB-C (10.0 mm) & J2 (8.6 mm) U-slots
//   2. 3.2 mm tactile switch hole, 3.2 mm strain-relief slot, & lid-clearance gauge U-channel
//   3. Probe-head 23.60 mm pocket, 0.40 mm side guide rails, & 22.90 mm blade exit collar slot
//   4. Tree-stand rim hook 8.50 mm U-saddle, 0.80 mm internal alignment rib, & mouth lead-in chamfer
module fit_coupon_print() {
    slice_y0     = 9.0;     // Captures J1 (py=9.7..19.7) and J2 (py=11.66..20.26)
    slice_y1     = 21.6;
    slice_d      = slice_y1 - slice_y0; // 12.6 mm tray slice
    tab_d        = 8.0;                 // Front gauge flange
    probe_test_d = 10.0;                // Probe-head pocket slice
    y_probe_0    = -(tab_d + probe_test_d + blade_collar_t); // -21.6
    gauge_in_w   = slice_d + 2 * lid_clear; // 13.2 mm
    coupon_h     = 8.80;

    // Coupon rim-fit test extension on +Y back edge (keeps J2 slot X=42.8, Y=2.66..11.26 open)
    c_hook_y_tip = slice_d;                         // 12.6 (clears J2 slot Y<=11.26)
    c_hook_y_in  = c_hook_y_tip + 11.70;            // 24.30 (matches 11.70 mm drop depth)
    c_hook_y_out = c_hook_y_in + hook_bridge_t;     // 28.30
    c_hook_rib_yc= c_hook_y_tip + (hook_rib_yc - hook_lip_y0); // 17.10

    translate([0, -y_probe_0, 0]) {
        union() {
            difference() {
                // Single unified outer solid for all sections (eliminates coplanar seams)
                union() {
                    // Main gauge flange + tray slice floor (Z=0..floor_t)
                    translate([0, -tab_d, 0])
                        cube([base_w, tab_d + slice_d, floor_t]);
                    // Probe-head & collar floor extension (Z=0..floor_t, overlaps into flange by eps)
                    translate([leg_x0, y_probe_0, 0])
                        cube([leg_w, probe_test_d + blade_collar_t + eps, floor_t]);
                    // Main tray middle slice walls (Z=floor_t-eps..coupon_h)
                    translate([0, 0, floor_t - eps])
                        cube([base_w, slice_d, coupon_h - floor_t + eps]);
                    // Lid-clearance gauge U-channel block on right side of front flange (x <= 41.6)
                    translate([26.0, -tab_d + 0.5, floor_t - eps])
                        cube([gauge_in_w + 2 * lid_skirt_t, tab_d - 1.0, 4.0 + eps]);
                    // Probe-head pocket & collar outer block (Z=floor_t-eps..6.0)
                    translate([leg_x0, y_probe_0, floor_t - eps])
                        cube([leg_w, probe_test_d + blade_collar_t + eps, 6.0 - floor_t + eps]);
                }

                // 3.2 mm button hole test (through floor)
                translate([5.5, -tab_d / 2, -eps])
                    cylinder(d = btn_hole_d, h = floor_t + 2 * eps);

                // 3.2 mm cable strain-relief slot test (through floor)
                translate([19.8, -tab_d + 2.0, -eps])
                    cube([strain_w, tab_d - 4.0, floor_t + 2 * eps]);

                // Main PCB pocket (Z=floor_t..coupon_h+eps)
                translate([wall_t, -eps, floor_t])
                    cube([pocket_w, slice_d + 2 * eps, coupon_h - floor_t + eps]);

                // Left USB-C slot
                translate([-eps, usbc_py - slice_y0 - usbc_w / 2, usbc_z0])
                    cube([wall_t + 2 * eps, usbc_w, coupon_h - usbc_z0 + eps]);

                // Right J2 slot
                translate([base_w - wall_t - eps, probe_py - slice_y0 - probe_w / 2, probe_z0])
                    cube([wall_t + 2 * eps, probe_w, coupon_h - probe_z0 + eps]);

                // Lid-clearance gauge channel slot
                translate([26.0 + lid_skirt_t, -tab_d + 0.5 - eps, floor_t])
                    cube([gauge_in_w, tab_d - 1.0 + 2 * eps, 4.0 + eps]);

                // Probe-head 23.60 mm pocket (Z=floor_t..6.0+eps)
                translate([bay_x0, y_probe_0 + blade_collar_t, floor_t])
                    cube([probe_bay_w, probe_test_d + eps, 6.0 - floor_t + eps]);

                // Blade exit 22.90 mm U-slot (Z=floor_t..6.0+eps)
                translate([leg_cx - blade_slot_w / 2, y_probe_0 - eps, floor_t])
                    cube([blade_slot_w, blade_collar_t + 2 * eps, 6.0 - floor_t + eps]);
            }

            // Main PCB rest ledges inside slice (Z=floor_t-eps..z_pcb_bot)
            translate([wall_t - eps, 0, floor_t - eps])
                cube([2.6 + pcb_clear + eps, slice_d, under_pcb + eps]);
            translate([base_w - wall_t - (2.6 + pcb_clear), 0, floor_t - eps])
                cube([2.6 + pcb_clear + eps, slice_d, under_pcb + eps]);

            // 0.40 mm side guide rails inside probe test pocket (Z=floor_t-eps..z_probe_bot)
            translate([bay_x0 - eps, y_probe_0 + blade_collar_t - eps, floor_t - eps])
                cube([probe_rail_w + eps, probe_test_d + eps, probe_rail_h + eps]);
            translate([bay_x1 - probe_rail_w, y_probe_0 + blade_collar_t - eps, floor_t - eps])
                cube([probe_rail_w + eps, probe_test_d + eps, probe_rail_h + eps]);

            // Rim-fit test gauge: inner reference wall (matching lid right outer face X=44.30)
            // + full 8.50 mm U-saddle hook with 0.80 mm internal alignment rib & mouth chamfer
            translate([hook_neck_x0, slice_d - wall_t + eps, 0])
                cube([hook_slot_x0 - hook_neck_x0, c_hook_y_in - (slice_d - wall_t) + 1.0, coupon_h]);

            linear_extrude(height = coupon_h, convexity = 6)
                hook_profile_2d(
                    hook_neck_x0, hook_slot_x1, hook_outer_x1,
                    c_hook_y_in, c_hook_y_out, c_hook_y_tip, c_hook_rib_yc
                );
        }
    }
}

// --- Reference Main PCB & Component Keepouts (visualization only) ---
module pcb_and_keepouts_asm() {
    color([0.08, 0.45, 0.18])
        pcb_box(0, 0, pcb_w, pcb_d, z_pcb_bot, z_pcb_bot + pcb_t);

    // Antenna keepout volume (amber)
    color([1.0, 0.65, 0.0, 0.35])
        pcb_box(ant_x0, ant_y0, ant_x1, ant_y1, z_pcb_top, z_pcb_top + 3.2);

    // U2 ESP32-C3-WROOM-02
    color([0.75, 0.78, 0.80])
        pcb_box(px(109.5), py(121.5), px(127.5), py(107.5), z_pcb_top, z_pcb_top + 3.2);
    color([0.12, 0.12, 0.14])
        pcb_box(px(109.5), py(107.5), px(127.5), py(101.5), z_pcb_top, z_pcb_top + 0.8);

    // J1 USB-C receptacle
    color([0.70, 0.72, 0.75])
        pcb_box(px(99.525), py(119.77), px(106.88), py(110.83), z_pcb_top, z_pcb_top + 3.26);

    // J2 3-pin header insulator + right-angle / low-profile pins
    color([0.15, 0.15, 0.18])
        pcb_box(px(134.73), py(117.85), px(137.27), py(110.23), z_pcb_top, z_pcb_top + 2.54);

    // SW1 & SW2 tactile switches
    for (kx_sw = [105.4, 133.6]) {
        color([0.82, 0.82, 0.84])
            pcb_box(px(kx_sw - 3.05), py(129.15), px(kx_sw + 3.05), py(125.45), z_pcb_top, z_pcb_top + 1.5);
        color([0.2, 0.2, 0.2])
            pcb_box(px(kx_sw - 1.35), py(127.95), px(kx_sw + 1.35), py(126.65), z_pcb_top + 1.5, z_pcb_top + 2.5);
    }

    // Passives & LDO/ESD ICs
    color([0.65, 0.45, 0.25]) {
        pcb_box(px(103.7), py(102.9), px(105.3), py(102.1), z_pcb_top, z_pcb_top + 0.9);
        pcb_box(px(105.5), py(108.75), px(106.5), py(108.25), z_pcb_top, z_pcb_top + 0.6);
        pcb_box(px(105.73), py(106.73), px(106.27), py(105.67), z_pcb_top, z_pcb_top + 0.5);
        pcb_box(px(112.7), py(128.45), px(114.3), py(125.55), z_pcb_top, z_pcb_top + 1.2);
        pcb_box(px(121.7), py(128.75), px(123.3), py(125.85), z_pcb_top, z_pcb_top + 1.2);
    }
}

// --- Representative Capacitive Soil Moisture Sensor v2.0 (visualization only) ---
module probe_ref_asm() {
    head_w   = 22.80;
    blade_w  = 21.00;
    blade_l  = 75.00;
    head_l   = 21.00;
    // Probe head PCB (sits at Y = -37.5 .. -16.5, Z = 2.0 .. 3.6)
    color([0.08, 0.12, 0.14])
        translate([leg_cx - head_w / 2, y_probe_top - head_l - 0.5, z_probe_bot])
            cube([head_w, head_l, probe_pcb_t]);
    // External sensing blade exiting through 22.90 x 2.50 mm slot
    color([0.08, 0.12, 0.14])
        translate([leg_cx - blade_w / 2, y_probe_top - head_l - 0.5 - blade_l, z_probe_bot])
            cube([blade_w, blade_l + 0.5, probe_pcb_t]);
    // Copper sensing traces on blade
    color([0.82, 0.66, 0.30])
        translate([leg_cx - (blade_w - 4.0) / 2, y_probe_top - head_l - blade_l + 4.0, z_probe_top - 0.05])
            cube([blade_w - 4.0, blade_l - 8.0, 0.10]);
    // Representative 3-pin JST-PH 2.0 connector + plug + cable stack on probe head
    color([0.92, 0.92, 0.90])
        translate([leg_cx - 4.0, y_probe_top - 5.5, z_probe_top])
            cube([8.0, 7.0, 5.5]);
    // Representative TL555 / regulator SMD parts on probe head
    color([0.18, 0.18, 0.20])
        translate([leg_cx - 3.0, y_probe_bot + 5.0, z_probe_top])
            cube([6.0, 5.0, 1.8]);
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
} else if (part == "probe_ref") {
    probe_ref_asm();
} else {
    color([0.22, 0.48, 0.72]) case_base_asm();
    pcb_and_keepouts_asm();
    probe_ref_asm();
    translate([0, 0, 18.0])
        color([0.85, 0.88, 0.90, 0.85]) case_lid_asm();
}
