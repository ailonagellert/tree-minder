# Compact PCB finish report

Final routed board in this directory.

- 39 x 30 mm, two copper layers
- **All 17 footprints on F.Cu**
- DRC: 0 violations, 0 unconnected pads, 0 footprint errors
- ERC: 0 messages after normalizing generated schematic whitespace
- Antenna keepout: 108.5-128.5 mm x 101.0-107.5 mm, no copper/pads/tracks/vias
- J2 is a 3-pin 2.54 mm header for the ALMOCN probe
- C5 adds the 1 uF EN-to-GND RC delay capacitor
- U3 adds USB ESD protection on D-, D+, VBUS and GND
- U2 restored to top side so the design no longer forces two-sided SMT assembly

See `TOP_SIDE_RESULT.md` for the top-side feasibility verification and `fab/` for fabrication files.
