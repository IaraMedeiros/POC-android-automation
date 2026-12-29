# Android Automation Case Study Report

## Execution record

- Date and time: 2026-12-29
- Tester: Iara Barros
- Second device: Iphone 12
- Device model / Android version: Redmi 24090RA29G / Android 14
- Appium / UiAutomator2 versions: Appium 4.1.0 / UiAutomator2 10.13.0
- Python version: 3.14.11
- Tested package IDs: `com.miui.calculator`, `com.miui.notes`
- Pytest commands:
  - `python -m pytest tests/test_bluetooth.py -v`
  - `python -m pytest tests/test_pairing.py -v`
  - `python -m pytest tests/test_performance.py -v`
- Overall result: All tests passed

## Scenario outcomes

| Scenario | Status (passed / failed / skipped / not run) | Evidence | Notes |
| --- | --- | --- | --- |
| Bluetooth enable / disable / repeat | Passed | Pytest execution completed in 17.56 seconds | MIUI control-center tile toggled through Appium and state verified through ADB |
| Bluetooth pairing | Passed, including clean unpair/re-pair | Initial execution: 1 passed in 25.82 seconds; clean unpair/re-pair rerun: 1 passed in 18.10 seconds | Iphone 12 was removed, rediscovered, paired/saved, and verified through ADB |
| App switching / stability | Passed | 10 switches in 26.47 seconds; report in `reports/performance.json` | Calculator and Notes switched repeatedly with no failures or detected crash/ANR lines |

## Performance results

- Sample count: 10
- Average switch response time: 0.7286 seconds
- Maximum switch response time: 0.987 seconds
- Failure rate: 0.0% (0 failures)
- Memory observations: Calculator ranged from 83,656 to 93,240 KB in the samples; Notes ranged from 98,173 to 139,770 KB
- CPU observations: Matching package processes were observed in `top` for Calculator and Notes
- Crash / ANR observations: No matching crash or ANR lines were found in the bounded logcat tail

## Findings and limitations

- Findings: Bluetooth enable/disable repeated successfully on the physical MIUI device. The test uses the control-center Bluetooth tile because the Settings activity is redirected by this MIUI build.
- Pairing findings: The second device was discovered and verified as saved/bonded during the first successful run. The POC distinguishes bonding from an active Bluetooth profile connection.
- Clean retry findings: Iphone 12 was removed from the Redmi active ADB bonded-device list, rediscovered, and bonded successfully. The final clean unpair/re-pair rerun passed in 18.10 seconds.
- Device or OS limitations: 
- Android Automotive distinction:
- Follow-up work: 

## Evidence index
- Executed toggle evidence: `1 passed in 17.56 seconds`.
- Executed pairing evidence: initial run `1 passed in 25.82 seconds`; Iphone 12 was saved/bonded on the Xiaomi device.
- Clean unpair/re-pair evidence: `1 passed in 18.10 seconds`; Iphone 12 was rediscovered and verified as bonded/saved.
- Performance evidence: 10 screenshots in `evidence/`, raw logcat in `evidence/logcat-tail.txt`, and latest metrics in `reports/performance.json` (10 samples, 0.7286-second average, 0.987-second maximum, 0% failures).