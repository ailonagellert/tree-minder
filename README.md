# TreeMinder

TreeMinder is a DIY Christmas tree water monitor built around an ESP32-C3. It tells you whether the probe tip is **Wet** or **Dry** on a local web page. Dry means the tip is out of the water, not necessarily that the stand is empty. No app, account, cloud service, or Home Assistant is required.

**Prototype:** The firmware and status screen have been exercised on a bench unit. Validate the probe and the finished installation yourself. This is not a fire alarm, and it does not refill the stand.

## Parts and wiring

- ESP32-C3 development board with 4 MB flash and native USB for this configuration.
- A 3.3 V-compatible analog capacitive probe; confirm its supply and output limits before connecting it.
- USB power, three wires, and an enclosure or clip to keep the board and probe connector dry.

With the board unplugged, connect probe `VCC` to `3V3`, `GND` to `GND`, and analog `AO` to **GPIO4**. Use the actual GPIO markings, not wire colors or the pin’s position on the board. Keep the electronics above the highest water line. Do not leave a bare or unrated probe immersed long-term; use a probe rated for the installation.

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

1. Join **TreeMinder Setup** using your setup password. If the captive portal doesn’t open, visit `http://192.168.4.1/` on that setup network.
2. Choose your 2.4 GHz home Wi-Fi and enter the password **on the device setup page**. Switch your phone back to home Wi-Fi and open the status link shown by TreeMinder. The local HTTP page is for a trusted LAN; do not expose it to the internet.
3. The status page displays **Wet**, **Dry**, or an uncertain/unavailable state. **Technical details → Check probe** shows a read-only wet/dry check and the raw reading. It does not save or change the alarm threshold.
4. Before handing off a unit, check the actual probe in and out of water. Adjust `probe_wet_max`, `probe_dry_min`, and `probe_plausible_floor` in the firmware if needed, then rebuild. Mount the probe so dry triggers while the trunk's cut end is still submerged. Test the real refill transition and recovery in place; the supplied limits are bench defaults, not universal calibration.

The setup network appears after about 15 seconds without a connection and times out after 10 minutes. Power-cycle to retry if the setup window expired. If your phone closes the setup page or doesn't follow the link, find the device IP in your router's client list or the USB serial `HOME_WIFI_CONNECTED` log, then open `http://<device-ip>/status` while on your home network.

### Refill signal and audio roadmap

The bench refill signal waits 30 seconds above 1.55 V before sending three logic pulses on GPIO5. It re-arms after 15 seconds below 1.25 V. This is separate from the status page’s Wet/Dry/unknown classification. GPIO5 is **not** a speaker output; do not connect a low-impedance speaker directly.

The plan is to play one short “O Christmas Tree” phrase per sustained low-water event, re-arm after refill, and offer a physical mute switch, all without Wi-Fi. A MAX98357A I²S board is a candidate for driving an 8 Ω, 1 W speaker at a suitable power level. The amplifier, melody, switch, and audible alarm have not been implemented or verified.

## 3D-printed enclosure

[Download the rigid v8 STL plate](hardware/esp32_moisture_case_L_plate_rigid_v8.stl). It contains both rigid shell halves, laid out in millimeters (about **96.7 × 47.3 × 20.3 mm** overall). This is the **rigid geometry from the v8 multi-material design**, not the matching TPU plate or a saved slicer profile. Import at 100% scale and inspect the toolpath preview before printing. The file does not include printer settings, and fit on other ESP32 or probe variants is not guaranteed. The case is not waterproof.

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

Original TreeMinder material and the enclosure export are provided under [MIT](LICENSE). The build scripts quote and patch portions of the `wifi` and `captive_portal` components from [ESPHome 2026.11.1](https://github.com/esphome/esphome/tree/2026.11.1). ESPHome excerpts, including those in the generators, retain their [upstream license terms](LICENSE-ESPHome): GPLv3 for the C++/runtime code and MIT for Python and other covered materials. Generated components and firmware binaries are not checked in. If you distribute compiled firmware, comply with the upstream licenses, including the GPLv3 corresponding-source requirements.
