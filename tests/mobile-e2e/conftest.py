import os

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options

APP_PACKAGE = "com.anonymous.paletteapp"
APPIUM_URL = os.environ.get("APPIUM_URL", "http://127.0.0.1:4723")
DEVICE_NAME = os.environ.get("ANDROID_DEVICE", "emulator-5554")


@pytest.fixture(scope="session")
def driver():
    """Appium 세션은 전체 테스트에서 하나만 만들어 재사용한다 (세션 생성이 느리기 때문)."""
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = DEVICE_NAME
    options.app_package = APP_PACKAGE
    options.app_activity = ".MainActivity"
    options.no_reset = True  # 앱 초기화는 아래 fresh_app에서 직접 한다
    options.auto_grant_permissions = True
    options.new_command_timeout = 300

    appium_driver = webdriver.Remote(APPIUM_URL, options=options)
    yield appium_driver
    appium_driver.quit()


@pytest.fixture(autouse=True)
def fresh_app(driver):
    """테스트마다 앱 데이터(저장된 로그인 토큰 포함)를 지우고 새로 실행한다.

    앞 테스트의 로그인 상태가 남으면 결과가 실행 순서에 따라 달라지기 때문.
    """
    driver.terminate_app(APP_PACKAGE)
    driver.execute_script("mobile: clearApp", {"appId": APP_PACKAGE})
    driver.activate_app(APP_PACKAGE)
    yield
