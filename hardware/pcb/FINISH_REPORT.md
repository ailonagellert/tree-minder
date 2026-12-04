# Compact PCB finish report

The routed board in this directory was produced from the frozen schematic/netlist and then re-verified independently with KiCad 9.0.8.

- 39 x 30 mm, two copper layers
- 17 footprints; U2 on B.Cu, all other parts on F.Cu
- DRC: 0 violations, 0 unconnected pads, 0 footprint errors
- Antenna keepout: 108.5-128.5 mm x 101.0-107.5 mm, no copper/pads/tracks/vias
- J2 is a 3-pin 2.54 mm header for the ALMOCN probe
- C5 adds the 1 uF EN-to-GND RC delay capacitor
- U3 adds USB ESD protection on D-, D+, VBUS and GND

See `FINISH_ROUTE_REPORT.md` for the routing repair notes and `fab/` for fabrication files.
