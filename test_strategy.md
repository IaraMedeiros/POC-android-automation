# Test Strategy – Android Automation

## 1. Environment and Technologies

| Tool | Purpose |
|---|---|
| Python | Programming language |
| Appium | Mobile automation framework |
| UiAutomator2 | Android UI automation |
| Appium Python Client | Integration between Python and Appium |
| Pytest | Test execution and organization |
| ADB | Device communication and diagnostics |
| OpenCV | Screenshot analysis and black screen detection |
| NumPy | Image processing and statistical calculations |
| VS Code | Development environment |

## 2. Test Scenarios

The test scenarios are organized into three groups: native Bluetooth settings, device pairing, and performance and stability monitoring.

### 2.1 Bluetooth – Native Settings

**Objective:** Validate Bluetooth activation, deactivation, and state toggling on Android.

```gherkin
Feature: Bluetooth Settings

  Scenario: Enable Bluetooth
    Given Bluetooth is disabled
    When the user opens the Bluetooth settings
    And enables Bluetooth
    Then Bluetooth should be enabled

  Scenario: Disable Bluetooth
    Given Bluetooth is enabled
    When the user opens the Bluetooth settings
    And disables Bluetooth
    Then Bluetooth should be disabled

  Scenario: Toggle Bluetooth repeatedly
    Given Bluetooth is in a known state
    When the user toggles Bluetooth repeatedly
    Then each state change should complete successfully
```

### 2.2 Bluetooth Pairing Between Android and iOS

**Objective:** Validate device discovery and Bluetooth pairing between two devices.

```gherkin
Feature: Bluetooth Pairing Between Devices

  Scenario: Discover secondary device
    Given Bluetooth is enabled on both devices
    When the Android device searches for available devices
    Then the secondary device should be identified

  Scenario: Initiate pairing
    Given the secondary device is available
    When the user selects the device for pairing
    Then a pairing request should be initiated

  Scenario: Confirm pairing
    Given a pairing request has been received
    When the request is confirmed
    Then both devices should complete the pairing process

  Scenario: Verify pairing status
    Given the pairing process has been completed
    When the pairing status is checked
    Then the expected device should be identified as paired
```

### 2.3 Performance and Stability

**Objective:** Monitor application behavior during repeated app switching, identifying slow transitions, black screens, and potential freezes.

```gherkin
Feature: Performance and Stability Monitoring

  Scenario: Switch between applications
    Given the applications are available
    When the user switches between them repeatedly
    Then the transitions should complete successfully
    And the applications should remain responsive

  Scenario: Measure transition time
    Given the applications are available
    When a transition between applications occurs
    Then the transition time should be recorded

  Scenario: Detect potential black screens
    Given a transition between applications has occurred
    When a screenshot is captured
    Then the image should be analyzed
    And potential black screens should be recorded

  Scenario: Monitor device resources
    Given the app switching test is running
    When system resources are queried
    Then available CPU and memory information should be recorded

  Scenario: Identify errors in system logs
    Given the performance test has been executed
    When system logs are analyzed
    Then relevant errors, ANRs, and crashes should be identified
```

## 3. Test Execution Strategy

Test execution will follow this sequence:

1. Validate communication with the Android device.
2. Execute Bluetooth configuration tests.
3. Execute device pairing tests.
4. Execute application switching tests.
5. Analyze results and collected evidence.

Functional tests will be executed according to their defined scenarios. For performance testing, an initial target of 20 to 30 application transitions will be performed to help identify potential intermittent issues.

Whenever possible, tests should start from a known device state to avoid dependencies between executions.

## 4. Monitoring and Evidence Collection

The following evidence will be collected during execution:

- Screenshots of test scenarios and potential failures.
- Appium logs and ADB Logcat.
- Individual application transition times.
- Available CPU and memory information.
- Pytest execution results.

The performance metrics considered will be:

| Metric | Description |
|---|---|
| Average | Average application transition time |
| Maximum | Longest recorded transition time |
| p95 | 95th percentile of transition times |
| Failure Rate | Percentage of unsuccessful transitions |
| Black Screens | Number of potential black screen occurrences detected |
| CPU and Memory | Resource consumption during execution |

Black screen detection will be performed using OpenCV by analyzing screenshot pixel values. Since dark application interfaces may generate false positives, results will be correlated with additional screenshots and system logs.

## 5. Result Analysis

Test results will be classified as:

- **PASS:** Expected behavior was confirmed.
- **FAIL:** Actual behavior differed from the expected result.
- **BLOCKED:** Execution was prevented by a dependency or limitation.
- **SKIPPED:** Test was intentionally not executed.

In case of failure, screenshots, logs, and corresponding metrics will be analyzed to identify the root cause and evaluate whether the issue can be reproduced.

Performance results will be presented considering response times, black screen occurrences, failures, and relevant system events. When no product-defined thresholds are available, metrics will be used as a reference for analysis rather than establishing arbitrary pass/fail criteria.

## 6. Deliverables

- Automated test scripts.
- Documented test scenarios.
- Execution evidence.
- Diagnostic logs.
- Performance metrics report.
- Summary of results and identified issues.
