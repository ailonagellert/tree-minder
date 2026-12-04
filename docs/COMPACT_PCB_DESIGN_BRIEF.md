# TreeMinder compact PCB + new enclosure design brief

## Decision

Yes. A custom PCB can be much smaller than the current bench/dev-board assembly, and the enclosure should be designed around the final PCB outline instead of forcing the PCB into the existing rigid v8 plate. The current `esp32_moisture_case_L_plate_rigid_v8.stl` remains the prototype enclosure; it is not the target for this revision.

AI tools can help with architecture, schematic generation, part selection, placement, routing, and design review, but they do not remove engineering verification. [27] Use them as copilots: generate candidates, then review and refine them. [27]

## Assumptions for revision A

- USB-C power and local firmware flashing, matching the current USB-first product direction.
- Same capacitive probe interface: 3V3, GND, analog input.
- Same FCC-module path: ESP32-C3-WROOM-02-N4 under FCC ID 2AC7Z-ESPC3WROOM. [16][20]
- No audio circuit in revision A. The MAX98357A remains a future bench option only; no speaker driver is placed on this PCB.
- No second radio, no external antenna, no battery circuit.

## Proposed compact board

Starting target, not yet a verified fit: **about 35 mm x 25 mm**, with the ESP32-C3-WROOM-02 radio/antenna at one short end and the USB-C connector at the opposite end.

| Function | Part / constraint |
|---|---|
| Radio | Espressif ESP32-C3-WROOM-02-N4, 18.0 x 20.0 x 3.2 mm, on-board PCB antenna. [16][17] |
| Power | AP2112K-3.3TRG1 3.3 V 600 mA LDO. [21] |
| USB | GCT USB4105-GF-A-120 USB-C receptacle; two 5.1 kOhm CC pulldowns. [22][24] |
| Probe | JST PH 3-position right-angle header, 3V3 / GND / analog. [23] |
| Controls | BOOT and RESET tactile switches. |
| Analog input | Probe AO to a module ADC-capable GPIO; confirm final pin before routing. |
| Passives | 10 uF input/output bulk, 0.1 uF local bypass, EN pullup. [25][26] |
| Keepout | Follow the Espressif land pattern, antenna keepout, and placement guidance exactly. [17] |

The module's grant is single modular, but the finished host still needs Part 15B digital-device compliance, labeling, manual language, RF-exposure conditions, and a lab/TCB scope review. [12][15][20] A new board and a new case are a new host integration, so they need that review before sale.

## New enclosure approach

1. Freeze the PCB outline and connector locations first.
2. Build a parametric case in OpenSCAD, not freeform Blender, because hole positions, wall clearances, and mating features need dimensions.
3. Keep the module antenna area clear of metal, water, and dense plastic; do not treat a sealed-looking box as RF-neutral.
4. Provide probe cable entry with strain relief and keep the electronics above the highest possible water line.
5. Include service access to USB-C and the two buttons.
6. Print a small fit coupon for the connector/button/probe interfaces before printing a full case.
7. Only after physical fit passes should the case be styled or branded.

## Verification gates

- **Schematic review:** netlist, power budget, EN/IO0 behavior, ADC pin, USB CC wiring.
- **PCB review:** module keepout, trace widths, clearance, connector footprints, silkscreen pin labels.
- **Electrical bring-up:** 3.3 V rail, USB enumeration, live analog reading, probe wet/dry separation.
- **RF/host review:** lab/TCB confirms grant conditions and Part 15B path. [12][15][20]
- **Enclosure fit:** printed coupon, then full print, then mounted reading and water-line check.
- **Retail gate:** no sale until the final host authorization path and installation behavior are verified.

## Next deliverables I can produce

- Schematic netlist and placement diagram for revision A.
- A compact PCB outline with keepout zones and connector placement.
- A parametric OpenSCAD enclosure sized to that outline.
- A fit coupon and print instructions.

Sources:
[12] https://transition.fcc.gov/oet/ea/presentations/files/apr11/5b.ModularTransmitters-JS.pdf — FCC Modular Transmitter Approvals presentation
[15] https://fcc.report/FCC-ID/2AC7Z-ESPC3WROOM/5875713.pdf — Espressif ESP32-C3-WROOM-02 FCC user manual
[16] https://www.digikey.com/en/products/detail/espressif-systems/ESP32-C3-WROOM-02-N4/14553031 — DigiKey ESP32-C3-WROOM-02-N4
[17] https://documentation.espressif.com/esp32-c3-wroom-02_datasheet_en.html — Espressif ESP32-C3-WROOM-02 datasheet
[20] https://apps.fcc.gov/oetcf/tcb/reports/Tcb731GrantForm.cfm?mode=COPY&RequestTimeout=500&tcb_code=&application_id=w5iGD3RSLdEixB6XhOGqdA%3D%3D&fcc_id=2AC7Z-ESPC3WROOM — FCC grant 2AC7Z-ESPC3WROOM
[21] https://www.digikey.com/en/products/detail/diodes-incorporated/AP2112K-3-3TRG1/4470746 — DigiKey AP2112K-3.3TRG1
[22] https://www.digikey.com/en/products/detail/gct/USB4105-GF-A-120/14559037 — DigiKey USB4105-GF-A-120
[23] https://www.digikey.com/en/products/detail/jst-sales-america-inc/S3B-PH-K-S/926627 — DigiKey S3B-PH-K-S
[24] https://www.digikey.com/en/products/detail/yageo/RC0402FR-075K1L/726624 — DigiKey RC0402FR-075K1L
[25] https://www.digikey.com/en/products/detail/yageo/RC0402FR-0710KL/726523 — DigiKey RC0402FR-0710KL
[26] https://www.digikey.com/en/products/detail/murata-electronics/GRM188R61A106KAALD/4905333 — DigiKey GRM188R61A106KAALD
[27] https://share.google/CzQhAL2xE5yZSvZAI — AI Tools for PCB Design: 10 Tools to Know in 2026
