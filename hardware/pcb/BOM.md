# TreeMinder Carrier PCB — Bill of Materials (BOM)

Source schematic: [treeminder.kicad_sch](treeminder.kicad_sch) and netlist [treeminder.net](treeminder.net).
Total component count: **15** (15 unique reference designators, 11 unique line items).

> **Note on Supplier SKUs:** No supplier SKU fields are populated on the symbols in `treeminder.kicad_sch` or `treeminder.net` (`Datasheet` is `"~"`). Where exact part numbers are specified in `TASK.md` or KiCad footprint names, they are listed in **MPN / Spec** below; distributor SKUs must be selected/confirmed before ordering.

| Item | References | Qty | Value | Footprint | MPN / Spec (from schematic / TASK.md) | Supplier SKU |
| --- | --- | ---: | --- | --- | --- | --- |
| 1 | `U2` | 1 | `ESP32-C3-WROOM-02-N4` | `Espressif:ESP32-C3-WROOM-02` | Espressif `ESP32-C3-WROOM-02-N4` (FCC ID `2AC7Z-ESPC3WROOM`) | Not populated in schematic |
| 2 | `U1` | 1 | `AP2112K-3.3` | `Package_TO_SOT_SMD:SOT-23-5` | Diodes Inc. `AP2112K-3.3` (3.3 V LDO, SOT-23-5) | Not populated in schematic |
| 3 | `J1` | 1 | `USB-C` | `Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal` | GCT `USB4105-GF-A-120` (16-pin USB 2.0 Type-C receptacle) | Not populated in schematic |
| 4 | `J2` | 1 | `PROBE` | `Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal` | JST `S3B-PH-K` (3-pin PH horizontal header, 2.00 mm pitch) | Not populated in schematic |
| 5 | `SW1` | 1 | `RESET` | `Button_Switch_SMD:SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS` | C&K `PTS636Sx25SMTRLFS` (SPST-NO tactile switch) | Not populated in schematic |
| 6 | `SW2` | 1 | `BOOT` | `Button_Switch_SMD:SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS` | C&K `PTS636Sx25SMTRLFS` (SPST-NO tactile switch) | Not populated in schematic |
| 7 | `R1`, `R2` | 2 | `5.1k` | `Resistor_SMD:R_0402_1005Metric` | Generic 0402 resistor, 5.1 kΩ (USB-C CC pulldowns) | Not populated in schematic |
| 8 | `R3` | 1 | `10k` | `Resistor_SMD:R_0402_1005Metric` | Generic 0402 resistor, 10 kΩ (EN pull-up) | Not populated in schematic |
| 9 | `R4`, `R5` | 2 | `0R` | `Resistor_SMD:R_0402_1005Metric` | Generic 0402 resistor, 0 Ω (USB D-/D+ series jumpers) | Not populated in schematic |
| 10 | `C1`, `C2` | 2 | `10uF` | `Capacitor_SMD:C_0603_1608Metric` | Generic 0603 MLCC capacitor, 10 µF (LDO VIN/VOUT) | Not populated in schematic |
| 11 | `C3`, `C4` | 2 | `0.1uF` | `Capacitor_SMD:C_0603_1608Metric` | Generic 0603 MLCC capacitor, 0.1 µF (decoupling) | Not populated in schematic |
