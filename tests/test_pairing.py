import os

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from utils.adb_manager import ADBManager


pytestmark = [
    pytest.mark.device,
    pytest.mark.pairing,
    pytest.mark.skipif(not os.getenv("PAIRING_DEVICE_NAME"), reason="PAIRING_DEVICE_NAME is not configured"),
]


def start_bluetooth_discovery(driver, adb):
    if adb.bluetooth_state() is False:
        adb.shell("settings", "put", "global", "bluetooth_on", "1")

    discovery_labels = ("Pair new device", "Pair new devices", "Available devices", "Scan", "Refresh")
    for label in discovery_labels:
        try:
            control = driver.find_element(
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().textContains("(?i){label}")',
            )
            if control.is_displayed():
                control.click()
                break
        except NoSuchElementException:
            continue
    adb.shell("cmd", "bluetooth_manager", "start-discovery", check=False)


def test_pair_with_named_discoverable_device(driver):
    device_name = os.environ["PAIRING_DEVICE_NAME"]
    adb = ADBManager()

    driver.execute_script("mobile: startActivity", {"action": "android.settings.BLUETOOTH_SETTINGS"})
    start_bluetooth_discovery(driver, adb)
    try:
        target = WebDriverWait(driver, 30).until(
            lambda current: current.find_element(AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().textContains("{device_name}")')
        )
    except TimeoutException:
        pytest.fail(f"Device '{device_name}' did not appear; confirm it is discoverable and Bluetooth is enabled")
    target.click()

    try:
        pair_button = WebDriverWait(driver, 15).until(
            lambda current: current.find_element(AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().textMatches("(?i)pair")')
        )
        pair_button.click()
    except (NoSuchElementException, TimeoutException):
        pass

    WebDriverWait(driver, 60).until(lambda _: adb.is_device_bonded(device_name))
    assert adb.is_device_bonded(device_name), f"'{device_name}' did not reach the bonded state"