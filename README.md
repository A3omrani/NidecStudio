# NidecStudio

**V0.3 — Laboratory Edition**

An ESP32-based standalone web controller and monitoring tool for the Embraco CF05D variable-speed compressor inverter. Built with MicroPython, HTML, CSS and JavaScript for laboratory prototyping and engineering diagnostics.

## Dashboard

![Dashboard](screenshots/dashboard.webp)

## Features

- RPM slider and numeric input, explicit start/apply and stop requests.
- Readback of configured speed, inverter temperature, power, DC bus voltage, power limitation, starting trials and operating status.
- Live trends and browser-side CSV recording (up to 3,600 samples).
- UART diagnostics, checksum validation, loopback test, independent TX/RX polarity and GPIO settings.
- Dark and light themes; standalone Wi-Fi access point; no external web assets.

## Screenshots

### Trends and CSV
![Trends](screenshots/trends.webp)

### Diagnostics
![Diagnostics](screenshots/diagnostics.webp)

### Settings
![Settings](screenshots/settings.webp)

Screenshots are rendered from the actual application and resized for repository previews (480 px wide); example trend data are simulated.

## Hardware and setup

- ESP32-WROOM-class board (ESP32-D0WD-V3, 4 MB flash), MicroPython 1.29.0.
- Default UART2: GPIO17 TX, GPIO16 RX, 600 baud, 8N1.
- Suitable electrical interface for the CF05D is required: **do not directly connect the 3.3 V GPIO output to the inverter input as a compliant interface.** Verify polarity, isolation, connector numbering and output pull-up according to the manufacturer's specifications. Disconnect mains before wiring.
- Python and `mpremote` on the host. Arduino IDE is not required.

## Installation

With MicroPython already installed, run `python -m pip install mpremote`. On Windows, execute `install.cmd COM18` (replace COM18 with your port), or use:

```sh
python -m mpremote connect COM18 fs cp protocol.py :protocol.py
python -m mpremote connect COM18 fs cp main.py :main.py
python -m mpremote connect COM18 fs cp index.html :index.html
python -m mpremote connect COM18 reset
```

Connect to Wi-Fi `NIDEC-Test` (lab default password `12345678`), then open `http://192.168.4.1`. Use only in a controlled laboratory network. Change the default AP password in `main.py` before broader use.

## Validation and limitations

V0.3 was reported working without issues by the project owner on the ESP32 setup. Full inverter/hardware validation and certification are not established. Speed readback is the commanded setpoint, not measured shaft speed. This prototype is not a safety controller or emergency stop and is not intended for unattended use. Confirm allowed speeds and operating conditions for the specific compressor and firmware. See [detailed setup and limitations](README.txt).

Protocol reference: Embraco CF05D Inverter Product Manual, May 2020, pp. 29–34 (manual not redistributed here).

## Project status

V0.3 is the baseline version for future development. The application source is preserved from the tested package. No software license has been selected yet.
