# TreeMinder compact PCB fabrication/assembly package

Generated from the current `treeminder.kicad_pcb` with the radio module on the top side.

## Files

- `treeminder-gerbers-drill.zip` — Gerber + Excellon drill package
- `gerbers/` — individual Gerber layers and `treeminder-job.gbrjob`
- `drill/` — Excellon drill file and SVG map
- `treeminder-pos.csv` — pick-and-place coordinates, mm, both sides
- `BOM_JLC.csv` — BOM with candidate LCSC part numbers

## Assembly notes

- Board: **39 × 30 mm, two copper layers**.
- **All 17 components are on F.Cu.** J2 is a through-hole 3-pin header and may need manual insertion.
- The previous bottom-side U2 placement was removed to avoid forcing two-sided SMT.
- U3 uses two of its four ESD channels; pins 4 and 6 are intentionally unconnected.
- C5 is the 1 µF EN-to-GND capacitor called for by Espressif's RC-delay guidance.

JLCPCB publishes separate Economic, Standard single-side, and Standard double-side setup/stencil fees. The published fee table at https://jlcpcb.com/help/article/pcb-assembly-price shows Economic setup $8.18, Standard single-side $25.56 and Standard double-side $51.12; prices may change, so confirm the live quote.

## Before requesting a real quote

Re-check every LCSC number in `BOM_JLC.csv` for current stock, price, packaging, and footprint match. Some listed parts had variable availability when checked. This package is for quoting/review, not a purchase authorization.

For 10 and 50 board quantities, supply:
1. `treeminder-gerbers-drill.zip`
2. `treeminder-pos.csv`
3. `BOM_JLC.csv`

Ask the assembler to confirm Economic PCBA eligibility for the all-top-side placement and to quote manual insertion for J2 if applicable.

Fabrication/assembly readiness is still gated on engineering review, fit with the new enclosure, RF exposure/antenna review, and Part 15B host compliance. DRC being clean is not product approval.
