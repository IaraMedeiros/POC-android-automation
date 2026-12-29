# Android Automation Case Study

A small physical-device proof of concept for Android Settings, Bluetooth pairing, and app-switching stability. A regular Android phone is not an Android Automotive environment; results are illustrative and must not be presented as automotive validation.

## Architecture

- `conftest.py` creates an Appium UiAutomator2 session, using `ANDROID_SERIAL` when supplied.
- `utils/adb_manager.py` reads device state, foreground activity, memory, and logcat through ADB.
- `utils/screenshot_analyzer.py` uses OpenCV to flag screenshots that are almost entirely dark. This is a heuristic, not visual diagnosis.
- `utils/performance_monitor.py` writes summary metrics and per-switch samples as JSON.
- `tests/` contains Bluetooth toggle, optional pairing, and app-switching tests.
- `evidence/` and `reports/` receive screenshots, logs, and machine-readable results.

## Requirements

- Windows, macOS, or Linux with Python 3.10+ available.
- Android Platform Tools (`adb`) on `PATH`.
- A physical Android device with Developer options and USB debugging enabled, connected by USB and authorized on its screen.
- Appium 2 with the UiAutomator2 driver. No Android Studio or emulator is required.
- For performance checks, two installed apps with known package IDs. The second Bluetooth device must be discoverable for pairing.

Check the USB connection with `adb devices`; the device should show as `device`, not `unauthorized`.

## Installation

In PowerShell from the project directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
npm install --global appium
appium driver install uiautomator2
```

Start the Appium server in a separate terminal:

```powershell
appium
```

Set the serial if more than one device is attached (otherwise ADB's single-device default is used):

```powershell
$env:ANDROID_SERIAL = "YOUR_DEVICE_SERIAL"
```

## Run

Bluetooth enable/disable, repeated twice each:

On the tested MIUI/Android 14 device, the test expands the control center and uses its `Bluetooth,On` / `Bluetooth,Off` accessibility tile; ADB independently verifies the state. Vendor UI differences may require another locator.

```powershell
python -m pytest tests/test_bluetooth.py -v
```

Pairing: put the second device in discoverable/pairing mode, set its displayed Android Settings name, and run:

```powershell
$env:PAIRING_DEVICE_NAME = "Second device name"
pytest tests/test_pairing.py -v
```

The test selects the target and accepts an Android-side Pair prompt when present. Confirm any prompt on the second device manually; iOS-side confirmation cannot be automated from this Android host. Pairing state is verified from the Android Bluetooth service dump, which varies by vendor and OS version.

Performance: set two package IDs for apps already installed on the phone:

```powershell
$env:APP_PACKAGE = "com.example.first"
$env:SECOND_APP_PACKAGE = "com.example.second"
$env:PERFORMANCE_ITERATIONS = "5"
pytest tests/test_performance.py -v
```

Optional settings: `APPIUM_SERVER_URL` (default `http://127.0.0.1:4723`), `ANDROID_DEVICE_NAME` (default `Android`), `EVIDENCE_DIR` (default `evidence`), and `PERFORMANCE_REPORT` (default `reports/performance.json`).

## Results and limitations

- Screenshots and the bounded logcat tail are written under `evidence/`; response-time samples and average, maximum, and failure-rate metrics are written to `reports/performance.json`.
- OpenCV flags frames with at least 97% of pixels at or below a near-black threshold. This may flag loading or intentionally dark screens; inspect the saved image before calling it a defect.
- ADB CPU collection records matching process lines from `top` when the Android build exposes package names; it can be empty on some devices. Memory comes from `dumpsys meminfo`.
- Crash/ANR detection scans a bounded logcat tail and can include events from before the test. Correlate timestamps and inspect the raw log before attributing an event to a test.
- Bluetooth Settings labels, accessibility structure, and `dumpsys` output differ across Android vendors. These tests require adjustment if the device's UI differs.
- Pairing requires the second device to be available; iPhone confirmation is manual. A regular phone cannot validate Android Automotive behavior.
- A test is only considered executed when its pytest result is `PASSED`; skipped tests and unrun scenarios must be reported separately. No device results are claimed by this starter project.

## Suggested case-study report

Record the device model, Android version, Appium/UiAutomator2 versions, package IDs, pytest summary, scenario outcomes (passed/failed/skipped/not run), average and maximum switch times, failure rate, evidence paths, relevant log findings, and limitations. Keep raw screenshots and logcat alongside the report so each conclusion is traceable.