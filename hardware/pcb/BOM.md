# Bill of materials — compact carrier PCB

Quantities are per assembled board. LCSC numbers are candidate parts sourced from public LCSC product pages; **current stock, price, packaging, and footprint match must be re-checked before ordering**.

| Item | Refs | Qty | Value | Footprint | MPN / spec | LCSC (candidate) |
|---|---|---:|---|---|---|---|
| 1 | U2 | 1 | ESP32-C3-WROOM-02-N4 | ESP32-C3-WROOM-02 | ESP32-C3-WROOM-02-N4 | C2934560 |
| 2 | U1 | 1 | AP2112K-3.3 | SOT-23-5 | AP2112K-3.3TRG1 | C51118 |
| 3 | U3 | 1 | USBLC6-4SC6 | SOT-23-6 | USBLC6-4SC6 | C111212 |
| 4 | J1 | 1 | USB-C | GCT USB4105 16P | USB4105-GF-A-120 | C5184243 |
| 5 | J2 | 1 | PROBE 2.54 | 1x03 2.54 mm vertical | 2.54-1*3P | C49257 |
| 6 | SW1, SW2 | 2 | RESET / BOOT | PTS636 SMD tactile | PTS636 SMG25J SMTR LFS | C2801452 |
| 7 | R1, R2 | 2 | 5.1k | 0402 | 0402WGF5101TCE | C25905 |
| 8 | R3 | 1 | 10k | 0402 | RC0402FR-0710KL | C60490 |
| 9 | R4, R5 | 2 | 0R | 0402 | RC0402FR-070RL | C106231 |
| 10 | C1, C2 | 2 | 10uF | 0603 | CL10A106MA8NRNC | C96446 |
| 11 | C3, C4 | 2 | 0.1uF | 0603 | CC0603KRX7R9BB104 | C14663 |
| 12 | C5 | 1 | 1uF | 0402 | CL05A105KA5NQNC | C52923 |

## Assembly notes

- U2 is on the **bottom side**; all other parts are on the top side.
- U3 pins 4 and 6 are intentionally unused.
- Footprint-to-part match, especially the tactile switches and USB connector, must be confirmed before assembly.

## Candidate part sources

- ESP32-C3-WROOM-02-N4: https://www.lcsc.com/product-detail/C2934560.html
- AP2112K-3.3TRG1: https://www.lcsc.com/product-detail/C51118.html
- USBLC6-4SC6: https://www.lcsc.com/product-detail/C111212.html
- USB4105-GF-A-120: https://www.lcsc.com/product-detail/usb-connectors_global-connector-technology-usb4105-gf-a-120_C5184243.html
- 2.54-1*3P header: https://www.lcsc.com/product-detail/C49257.html
- PTS636 SMG25J SMTR LFS: https://www.lcsc.com/product-detail/C2801452.html
- 5.1k 0402: https://www.lcsc.com/product-detail/C25905.html
- 10k 0402: https://www.lcsc.com/product-detail/C60490.html
- 0R 0402: https://www.lcsc.com/product-detail/C106231.html
- 10uF 0603: https://www.lcsc.com/product-detail/C96446.html
- 0.1uF 0603: https://www.lcsc.com/product-detail/C14663.html
- 1uF 0402: https://www.lcsc.com/product-detail/C52923.html
