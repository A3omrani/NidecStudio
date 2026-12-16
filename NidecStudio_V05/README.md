# NIDEC Studio V0.5.1

NIDEC Studio V0.5.1 — CF05D laboratory prototype
ESP32 WROOM / ESP32-D0WD-V3, MicroPython 1.29.0, 4 MB flash.

WINDOWS / USB
Run NIDEC.cmd and type a port number (11 or COM11). Select Open USB or Install.
Alternatively run install.cmd to enter the port at the prompt. No fixed port.
Before installation, close other serial users, disconnect the inverter and back
up your files. Opening a CH340 port can reboot the board. The installer expects
ESP32 MicroPython already installed. No Python or mpremote needed on Windows.
The launchers look for PowerShell 7 on PATH, then an installed Codex runtime
with PowerShell 7, and finally Windows PowerShell. Respect local script
signing policy. If scripts on a network drive are blocked, use a permitted
local copy or ask IT for a signed version. USB dashboard: http://127.0.0.1:18711/
Installation overwrites main.py, protocol.py, index.html and the two image
files after upload and hash checks. It preserves boot.py and uart.json.
Leave the USB console open while using the browser. Closing the console does
not stop a compressor. Reopen NIDEC.cmd to select another port.
Wi-Fi NIDEC-Test is OPEN. Forget an old secured profile if needed.
Open http://192.168.4.1 for full control, settings and diagnostics over Wi-Fi.
Anyone connected can issue commands. The session key is not user authentication.
Use only on a supervised bench. The USB launcher is optional.
Keep this prototype in a controlled laboratory. All wireless readings are public.
DEFAULTS
UART2: TX GPIO17, RX GPIO16, 600 baud, 8N1, TX and RX inverted.
Figure 4.6 in the CF05D manual shows high start bit and low stop bit.
RX inversion is inferred from optocoupler topology; verify on actual interface.
Change TX/RX polarity separately in Settings. Use Apply & save to persist UART settings in uart.json. Apply temporarily does not overwrite that file.
No additional libraries or internet required. Local USB or Wi-Fi.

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

Source: Embraco CF05D Inverter Product Manual, May 2020, pp. 29-34.
Host-side syntax and protocol tests performed; physical ESP32/inverter and
browser integration must still be verified. No firmware reflash required.

V0.5.1 | Diagnostics
Run loopback matrix only with inverter and adapter disconnected and TX linked
to RX. Run CF05D status scan only after securing equipment and verifying a
suitable interface. Eight profiles at 600 baud, five attempts each. Inverter
test reads only status. Cancel or completion restores active UART settings
and leaves polling paused. Explicitly resume when ready. Each scan replaces
the preceding in-memory result. A reboot starts standard polling again.
The internal RX pull-up is a diagnostic aid only. With the isolated TI board
use the separate 3.3 kohm pull-up to isolated 5 V at INA on side 2 instead
of the direct 3.3 V pull-up described for a non-isolated receiver above.
Use the external electrical design approved for your bench. Do not connect
the ESP32 directly. Laboratory use only. Wi-Fi is open.
