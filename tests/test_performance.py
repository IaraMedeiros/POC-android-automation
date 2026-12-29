import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

from utils.adb_manager import ADBManager
from utils.performance_monitor import write_report
from utils.screenshot_analyzer import analyze_screenshot


APP_PACKAGE = os.getenv("APP_PACKAGE")
SECOND_APP_PACKAGE = os.getenv("SECOND_APP_PACKAGE")
pytestmark = [
    pytest.mark.device,
    pytest.mark.performance,
    pytest.mark.skipif(
        not APP_PACKAGE or not SECOND_APP_PACKAGE,
        reason="Set APP_PACKAGE and SECOND_APP_PACKAGE to installed Android packages",
    ),
]


def test_app_switching_performance_and_stability(driver):
    adb = ADBManager()
    evidence_dir = Path(os.getenv("EVIDENCE_DIR", "evidence"))
    report_path = Path(os.getenv("PERFORMANCE_REPORT", "reports/performance.json"))
    evidence_dir.mkdir(parents=True, exist_ok=True)
    samples = []
    packages = (APP_PACKAGE, SECOND_APP_PACKAGE)
    repetitions = max(1, int(os.getenv("PERFORMANCE_ITERATIONS", "5")))

    for iteration in range(1, repetitions + 1):
        for package in packages:
            started = time.perf_counter()
            failure = None
            screenshot_path = evidence_dir / f"switch-{iteration}-{package.replace('.', '_')}.png"
            try:
                driver.activate_app(package)
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    if package in adb.foreground_activity():
                        break
                    time.sleep(0.5)
                else:
                    raise TimeoutError(f"{package} did not become the foreground app")

                if not driver.save_screenshot(str(screenshot_path)):
                    raise RuntimeError("Appium did not save a screenshot")
                screen = analyze_screenshot(screenshot_path)
                if screen["potential_black_screen"]:
                    raise AssertionError("Screenshot met the potential black-screen threshold")
            except Exception as error:
                screen = None
                failure = f"{type(error).__name__}: {error}"

            samples.append({
                "iteration": iteration,
                "package": package,
                "duration_seconds": round(time.perf_counter() - started, 3),
                "failure": failure,
                "screenshot": str(screenshot_path) if screenshot_path.exists() else None,
                "screen_analysis": screen,
                "foreground_activity": adb.foreground_activity(),
                "memory_total_kb": adb.package_memory_kb(package),
                "cpu_top_lines": [
                    line.strip() for line in adb.package_cpu_snapshot(package).splitlines()
                    if package in line or package.rsplit(".", 1)[-1] in line
                ][:3],
            })

    logcat = adb.logcat_tail()
    log_path = evidence_dir / "logcat-tail.txt"
    log_path.write_text(logcat, encoding="utf-8")
    crash_lines = [
        line for line in logcat.splitlines()
        if re.search(r"FATAL EXCEPTION|ANR in |Application Not Responding|has died", line, re.I)
    ]
    report = write_report(
        report_path,
        samples,
        {
            "captured_at_utc": datetime.now(timezone.utc).isoformat(),
            "packages": list(packages),
            "iterations": repetitions,
            "logcat_file": str(log_path),
            "crash_or_anr_log_lines": crash_lines,
            "limitations": "Logcat is a bounded tail and may include events outside this test run.",
        },
    )

    assert report["summary"]["failure_count"] == 0, f"Switch failures recorded in {report_path}"
    assert not crash_lines, f"Potential crash or ANR lines recorded in {report_path} and {log_path}"