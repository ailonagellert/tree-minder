# TreeMinder compact PCB fabrication/assembly package

Generated from `treeminder.kicad_pcb` at the same commit as the KiCad project.

## Files

- `treeminder-gerbers-drill.zip` — Gerber + Excellon drill package for board fabrication
- `gerbers/` — individual Gerber layers and `treeminder-job.gbrjob`
- `drill/` — Excellon drill file and SVG map
- `treeminder-pos.csv` — pick-and-place coordinates, mm, both sides
- `BOM_JLC.csv` — BOM with candidate LCSC part numbers

## Important assembly notes

- The board is **39 × 30 mm, two copper layers**.
- **U2 (ESP32-C3-WROOM-02-N4) is on the bottom side.** Assembly needs two-sided placement.
- U3 uses two of its four ESD channels; pins 4 and 6 are intentionally unconnected.
- J2 is now a **3-pin 2.54 mm header** to match the ALMOCN capacitive probe lead, replacing the earlier 2.00 mm JST PH part.
- C5 is the **1 µF EN-to-GND capacitor** called for by Espressif's RC-delay guidance.

## Before requesting a real quote

The LCSC numbers in `BOM_JLC.csv` are sourced from public LCSC product pages and must be re-checked for current stock, price, packaging, and footprint match before ordering. Some listed parts showed out-of-stock or variable availability when checked. This package is for quoting/review, not a purchase authorization.

For 10 and 50 board quantities, supply:
1. `treeminder-gerbers-drill.zip`
2. `treeminder-pos.csv`
3. `BOM_JLC.csv`

Ask the assembler to quote **two-sided SMT assembly**, and to confirm the bottom-side module placement and any additional setup fees.

Fabrication/assembly readiness is still gated on engineering review, fit with the new enclosure, RF exposure/antenna review, and Part 15B host compliance. DRC being clean is not product approval.
