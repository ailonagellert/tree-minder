# TreeMinder Build-BOM: FCC-module path

This is a build list for a **certified-radio path**, not a claim that a finished TreeMinder is FCC approved. The radio module itself has an FCC grant, but your assembled product still has host obligations: Part 15B digital emissions, labeling, manual language, RF exposure, antenna, and co-location conditions.[12][15][20]

## Radio choice

Use **Espressif ESP32-C3-WROOM-02-N4**, not the Teyleten ESP32-C3 Super Mini dev board we bought for the bench prototype. The WROOM-02 module is listed under FCC ID **2AC7Z-ESPC3WROOM** with **Single Modular** approval.[14][20] DigiKey's current listing is **1965-ESP32-C3-WROOM-02-N4CT-ND**; the module is 3.0–3.6 V Wi-Fi/BLE with a PCB-trace antenna and 280–345 mA transmit current.[16][17]

## BOM

| Qty | Part | Example source / SKU | Why |
|---:|---|---|---|
| 1 | ESP32-C3-WROOM-02-N4 | DigiKey 1965-ESP32-C3-WROOM-02-N4CT-ND | FCC-granted Wi-Fi/BLE radio module; 4 MB flash.[14][16][20] |
| 1 | Custom carrier PCB | Fab house of choice | Must follow Espressif land pattern, antenna keepout, EN/IO0/USB wiring, and module placement guidance.[17] |
| 1 | AP2112K-3.3TRG1 3.3 V 600 mA LDO | DigiKey AP2112K-3.3TRG1DICT-ND | 600 mA rating covers the module's 345 mA transmit peak.[16][21] |
| 2 | 10 µF 0603 X5R 10 V capacitor | DigiKey 490-12733-1-ND or active equivalent | LDO input/output bulk.[26] |
| 2 | 0.1 µF 0603 X7R capacitor | Any active equivalent | Local bypass near module/LDO; verify active stock at build time. |
| 2 | 5.1 kΩ 0402 resistor | DigiKey 311-5.10KLRCT-ND | USB-C CC1/CC2 pulldowns. |
| 1 | 10 kΩ 0402 resistor | DigiKey 311-10.0KLRCT-ND | EN pullup / boot control as required by carrier design. |
| 1 | GCT USB4105-GF-A-120 USB-C receptacle | DigiKey 2073-USB4105-GF-A-120CT-ND | Power and native USB serial/JTAG programming. |
| 1 | JST PH 3-position right-angle header | DigiKey S3B-PH-K-S / 455-1720-ND | 3V3, GND, and probe analog connection. |
| 2 | C&K PTS636SM43SMTR LFS tactile switch | DigiKey 108-PTS636SM43SMTRLFSCT-ND | BOOT and RESET. |
| 1 | Analog capacitive probe, 3.3 V compatible | Existing ALMOCN kit ASIN B09BMVS366, or qualified equivalent | Same sensor style used in the prototype; qualify it for the final installation. |
| 1 | Rigid v8 enclosure print | `hardware/esp32_moisture_case_L_plate_rigid_v8.stl` in this repo | Prototype enclosure, not waterproof and not fit-tested for retail. |
| 1 | FCC label / e-label | Artwork endpoint | Finished product must say `Contains FCC ID: 2AC7Z-ESPC3WROOM` if the module ID is not visible.[15] |
| 1 | User manual with FCC notices | Documentation | Include Part 15 statements and RF exposure/operating conditions.[15][20] |

## Build constraints from the grant

- The module grant requires listed antennas and the host integrator must meet RF-exposure conditions.[20]
- The FCC user manual says further transmitter testing is not required **only if** the integration conditions are met, but the host manufacturer is still responsible for other compliance requirements such as digital device emissions.[15]
- The grant text says separate approval is required for other operating configurations and specifies a 20 cm separation condition.[20] A tree-stand device is likely used close to people, so ask the lab whether your exact enclosure and use distance need additional RF-exposure work.
- Do not swap antennas, add another radio, or change the module layout without lab review.[12][20]

## Gate before sale

This BOM is a **starting point for lab scoping**, not permission to sell. Before listing units: get the carrier PCB reviewed, run Part 15B SDoC/certification work as applicable, produce the label/manual, and obtain written confirmation from a TCB or accredited lab for the final host.

Sources:
[12] https://transition.fcc.gov/oet/ea/presentations/files/apr11/5b.ModularTransmitters-JS.pdf — FCC Modular Transmitter Approvals presentation
[14] https://fccid.io/2AC7Z-ESPC3WROOM — FCC ID 2AC7Z-ESPC3WROOM filing
[15] https://fcc.report/FCC-ID/2AC7Z-ESPC3WROOM/5875713.pdf — Espressif ESP32-C3-WROOM-02 FCC user manual
[16] https://www.digikey.com/en/products/detail/espressif-systems/ESP32-C3-WROOM-02-N4/14553031 — DigiKey ESP32-C3-WROOM-02-N4
[17] https://documentation.espressif.com/esp32-c3-wroom-02_datasheet_en.html — Espressif ESP32-C3-WROOM-02 datasheet
[20] https://apps.fcc.gov/oetcf/tcb/reports/Tcb731GrantForm.cfm?mode=COPY&RequestTimeout=500&tcb_code=&application_id=w5iGD3RSLdEixB6XhOGqdA%3D%3D&fcc_id=2AC7Z-ESPC3WROOM — FCC grant 2AC7Z-ESPC3WROOM
[21] https://www.digikey.com/en/products/detail/diodes-incorporated/AP2112K-3-3TRG1/4470746 — DigiKey AP2112K-3.3TRG1
[26] https://www.digikey.com/en/products/detail/murata-electronics/GRM188R61A106KAALD/4905333 — DigiKey GRM188R61A106KAALD
