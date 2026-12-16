NIDEC Studio V0.3 — CF05D laboratory prototype
ESP32 WROOM / ESP32-D0WD-V3, MicroPython 1.29.0, 4 MB flash.

INSTALL (Windows CMD, after extracting this ZIP)
Close REPL with Ctrl+] if open. Run these commands in the extracted folder:
  python -m mpremote connect COM18 fs cp protocol.py :protocol.py
  python -m mpremote connect COM18 fs cp main.py :main.py
  python -m mpremote connect COM18 fs cp index.html :index.html
  python -m mpremote connect COM18 reset
Connect to Wi-Fi NIDEC-Test / 12345678, open http://192.168.4.1
Use Ctrl+F5 if the previous page remains cached.

DEFAULTS
UART2: TX GPIO17, RX GPIO16, 600 baud, 8N1, TX and RX inverted.
Figure 4.6 in the CF05D manual shows high start bit and low stop bit.
RX inversion is inferred from optocoupler topology; verify on actual interface.
Change TX/RX polarity separately in Settings. RAM settings reset at reboot.
No external libraries or internet required. AP-only operation.

TEST WITH ESP32 ONLY
With inverter fully disconnected, jumper GPIO17 to GPIO16 on ESP32.
Open Diagnostics > UART loopback test. Equal TX/RX polarity required.
AA 55 01 02 should echo unchanged. Remove jumper before real connection.
Resume polling after the test. No valid inverter responses without inverter.

INVERTER CONNECTION
CF05D manual p29: CN204 pin 1 inverter input, pin 2 signal ground,
pin 3 inverter output (open collector). Suitable electrical interface required.
Input valid high 4.5-15 V; ESP32 output 3.3 V is undefined for the inverter.
Do not apply 5 V or higher to ESP32 GPIO. Use external RX pull-up to 3.3 V
and an appropriate level interface; verify pin numbering and polarity.
Disconnect mains before wiring. Do not use YouControl simultaneously.
Do not use the software as an emergency stop or unattended controller.

OPERATION
Dashboard reads seven documented fields sequentially. Start/Apply sends a
single command only after a valid recent status and explicit confirmation.
No automatic start, retry, watchdog stop or periodic speed command.
Stop requests zero RPM; a reply is not proof of actual motor stoppage.
Read set speed is not measured shaft speed. Some speeds are forbidden by
firmware due to resonance. Five performance test points are not a guarantee
for every inverter/firmware. Verify all speeds before using them.

Trends show last 120 completed scan samples. CSV records up to 3600 samples
in the browser, only when recording is enabled. Export before reload/close.
CSV uses browser UTC time; requested RPM is the panel input, not a confirmed
command. Fields sampled sequentially, not simultaneously. Missing readings
are blank. Temperature uses signed 16-bit interpretation for negative values
(an assumption; the manual specifies scaling but not signed encoding).
Diagnostic log keeps 40 serial events. No raw HEX sending interface.

Source: Embraco CF05D Inverter Product Manual, May 2020, pp. 29–34.
Host-side syntax and protocol tests performed; physical ESP32/inverter and
browser integration must still be verified. No firmware reflash required.
