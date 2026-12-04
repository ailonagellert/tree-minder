<p align="center">
  <img src="docs/treeminder_readme_hero.jpg" alt="TreeMinder — ESP32-C3 Christmas Tree Water Monitor" width="100%" />
</p>

> **Illustration note:** The hero banner is AI-generated and retains embedded C2PA provenance. The enclosure views below are CAD renders, not photos of a printed unit.

# TreeMinder

TreeMinder is a DIY Christmas tree water monitor built around an ESP32-C3. It tells you whether the probe tip is **Wet** or **Dry** on a local web page—with no app, account, cloud service, or Home Assistant required.

> [!NOTE]
> **Prototype:** The firmware and status screen have been exercised on a bench unit. Validate the probe and the finished installation yourself. **Dry** means the probe tip is out of the water, not necessarily that the stand is completely empty. This is not a fire alarm, and it does not refill the stand.

## Highlights

- **Simple Wet / Dry status:** Local web status page on your home Wi-Fi (`http://<device-ip>/status`) with a read-only diagnostic probe view (`Technical details → Check probe`).
- **Local-first & private:** Captive-portal Wi-Fi provisioning (`TreeMinder Setup`) with no cloud dependency or external telemetry.
- **Rim-mounted 3D-printed case:** Stepped L-shaped clamshell designed to clip onto the tree stand basin rim and keep the ESP32-C3 and connectors above the water line. Real-stand fit is not verified.

## Compact PCB and enclosure (prototype revision)

The current hardware revision is a 39 × 30 mm one-sided carrier board using an FCC-granted ESP32-C3-WROOM-02-N4 module, a 2.54 mm probe header, EN RC delay capacitor, and USB ESD protection. KiCad sources, DRC, BOM, Gerbers and placement files are in [`hardware/pcb`](hardware/pcb). A parametric 3D-printable case for that board, with a separate fit coupon, is in [`hardware/enclosure`](hardware/enclosure). Both are prototypes: enclosure fit, RF exposure, Part 15B host compliance and real-stand mounting still need validation.

## Parts and wiring

- **ESP32-C3 development board** with 4 MB flash and native USB for this configuration.
- **3.3 V-compatible analog capacitive probe** — confirm its supply and output limits before connecting it.
- **USB power, three jumper wires, and an enclosure or clip** to keep the board and probe connector dry.

| Probe Pin | ESP32-C3 Pin | Notes |
| --- | --- | --- |
| `VCC` | `3V3` | Confirm 3.3 V compatibility before wiring |
| `GND` | `GND` | Common ground |
| `AO` | **GPIO4** | Analog moisture output |

> [!WARNING]
> With the board **unplugged**, wire using the actual GPIO markings—not wire colors or physical pin positions. Keep all electronics above the highest water line, and do not leave a bare or unrated probe immersed long-term; use a probe rated for the installation.

## Build and flash

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and use Python 3.12 with the pinned ESPHome version. From the repository root:

```sh
cd firmware
cp secrets.example.yaml secrets.yaml
# Edit secrets.yaml and replace the placeholder with your own unique setup password.
uv run --no-project --python 3.12 --with esphome==2026.11.1 python build_portal.py
uv tool run --python 3.12 --from esphome==2026.11.1 esphome compile tree-water-bench.yaml
uv tool run --python 3.12 --from esphome==2026.11.1 esphome run tree-water-bench.yaml
```

Select your ESP32-C3 USB serial device when prompted. Back up a board you are repurposing before flashing; a first install may replace its existing firmware or settings. The build script generates local ESPHome components from the pinned upstream package. Do not publish your `secrets.yaml`, generated components, or provisioning builds.

## Set up and check the probe

1. Join **TreeMinder Setup** using your setup password. If the captive portal doesn’t open automatically, visit `http://192.168.4.1/` on that setup network.
2. Choose your 2.4 GHz home Wi-Fi and enter the password **on the device setup page**. Switch your phone back to home Wi-Fi and open the status link shown by TreeMinder. The local HTTP page is for a trusted LAN; do not expose it to the internet.
3. The status page displays **Wet**, **Dry**, or an uncertain/unavailable state. **Technical details → Check probe** shows a read-only wet/dry check and the raw reading without saving or changing the alarm threshold.
4. Before handing off a unit, test the actual probe in and out of water. Adjust `probe_wet_max`, `probe_dry_min`, and `probe_plausible_floor` in the firmware if needed, then rebuild. Mount the probe so **Dry** triggers while the trunk's cut end is still submerged, and test the real refill transition and recovery in place (supplied limits are bench defaults, not universal calibration).

The setup network appears after about 15 seconds without a connection and times out after 10 minutes. Power-cycle to retry if the setup window expired. If your phone closes the setup page or doesn't follow the link, find the device IP in your router's client list or the USB serial `HOME_WIFI_CONNECTED` log, then open `http://<device-ip>/status` while on your home network.

### Refill signal and audio roadmap

The bench refill signal waits 30 seconds above `1.55 V` before sending three logic pulses on **GPIO5**, and re-arms after 15 seconds below `1.25 V`. This is separate from the status page’s Wet/Dry/unknown classification. **GPIO5 is not a speaker output**—do not connect a low-impedance speaker directly.

The plan is to play one short *"O Christmas Tree"* phrase per sustained low-water event, re-arm after refill, and offer a physical mute switch, all without Wi-Fi. A `MAX98357A` I²S board is a candidate for driving an `8 Ω`, `1 W` speaker at a suitable power level. The amplifier, melody, switch, and audible alarm have not been implemented or verified.

## 3D-printed enclosure

<p align="center">
  <img src="docs/treeminder_3d_exploded.png" alt="TreeMinder v8 exploded enclosure CAD concept" width="49%" />
  <img src="docs/treeminder_3d_mounted.png" alt="TreeMinder v8 CAD render on a tree stand basin rim (concept)" width="49%" />
</p>

[Download the rigid v8 STL plate](hardware/esp32_moisture_case_L_plate_rigid_v8.stl)

- **Print plate:** Both rigid clamshell halves laid out flat in millimeters (about **96.7 × 47.3 × 20.3 mm** overall). Inspect the slicer preview for orientation and support needs; no physical print test is recorded here.
- **Note on variant & print settings:** This is the **rigid geometry from the v8 multi-material design**, not the matching TPU plate or a saved slicer profile. Import at **100% scale** and inspect the toolpath preview before printing. Fit on other ESP32 or probe variants is not guaranteed, and the rigid-only case is not waterproof.

## Developer checks

From `firmware/`, after running `build_portal.py`:

```sh
uv run --no-project --python 3.12 --with playwright python -m playwright install chromium
uv run --no-project --python 3.12 --with playwright python test_portal.py
uv run --no-project --python 3.12 --with playwright python test_handoff.py
uv run --no-project --python 3.12 --with playwright python test_calibration.py
python3 test_portal_routes.py
c++ -std=c++17 -Wall -Wextra test_probe_status.cpp -o test_probe_status
./test_probe_status
```

Browser tests use simulated readings. The firmware compile and tests don’t establish physical fit, first-time phone handoff, or a working audible alarm.

## License

Original TreeMinder text, firmware, and enclosure STL are provided under [MIT](LICENSE). The hero banner was generated with Google's image tool and retains its C2PA provenance; the enclosure images are CAD renders. Those media files are included as documentation and may carry their own terms, so check provenance before reuse.

The build scripts quote and patch portions of the `wifi` and `captive_portal` components from [ESPHome 2026.11.1](https://github.com/esphome/esphome/tree/2026.11.1). ESPHome excerpts, including those in the generators, retain their [upstream license terms](LICENSE-ESPHome): GPLv3 for the C++/runtime code and MIT for Python and other covered materials. Generated components and firmware binaries are not checked in. If you distribute compiled firmware, comply with the upstream licenses, including the GPLv3 corresponding-source requirements.
