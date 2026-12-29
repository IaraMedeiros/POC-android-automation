import time

import pytest
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait

from utils.adb_manager import ADBManager


pytestmark = pytest.mark.device


def bluetooth_toggle(driver):
    try:
        return driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionMatches("(?i)Bluetooth,(On|Off)")',
        )
    except NoSuchElementException:
        pass

    for locator in (
        (AppiumBy.ID, "com.android.settings:id/switch_bar"),
        (AppiumBy.ID, "com.android.settings:id/switch_widget"),
        (AppiumBy.CLASS_NAME, "android.widget.Switch"),
    ):
        elements = driver.find_elements(*locator)
        visible_elements = [element for element in elements if element.is_displayed()]
        if visible_elements:
            return visible_elements[0]
    for text in ("Bluetooth", "Use Bluetooth"):
        try:
            return driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().text("{text}").instance(0)')
        except NoSuchElementException:
            continue
    raise NoSuchElementException("Bluetooth toggle was not found in Android Settings")


def open_bluetooth_settings(driver):
    adb = ADBManager()
    adb.shell("cmd", "statusbar", "expand-settings")
    WebDriverWait(driver, 15).until(lambda current: bluetooth_toggle(current).is_displayed())


def bluetooth_enabled(driver, adb):
    state = adb.bluetooth_state()
    if state is not None:
        return state
    return bluetooth_toggle(driver).get_attribute("checked") == "true"


def set_bluetooth(driver, adb, expected):
    toggle = bluetooth_toggle(driver)
    if bluetooth_enabled(driver, adb) != expected:
        toggle.click()
    WebDriverWait(driver, 15).until(lambda _: bluetooth_enabled(driver, adb) is expected)


def test_bluetooth_enable_disable_and_repeat(driver):
    adb = ADBManager()
    open_bluetooth_settings(driver)

    for expected in (True, False, True, False):
        set_bluetooth(driver, adb, expected)
        assert bluetooth_enabled(driver, adb) is expected
        time.sleep(1)