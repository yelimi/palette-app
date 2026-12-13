import os
import pytest
from appium import webdriver                              # Appium 서버와 연결하는 도구
from appium.options.android import UiAutomator2Options    # Android 연결 설정을 담는 객체 # UiAutomator2 : Android를 조작하는 Appium 드라이버 이름

APP_PACKAGE = "com.anonymous.paletteapp" # 테스트할 앱
APPIUM_URL = os.environ.get("APPIUM_URL", "http://127.0.0.1:4723") # appium 서버 주소
DEVICE_NAME = os.environ.get("ANDROID_DEVICE", "emulator-5554") # 테스트할 기기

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


@pytest.fixture(autouse=True) # autouse=True: 테스트 함수가 인자로 적지 않아도 모든 테스트 전에 자동으로 실행
def fresh_app(driver):
    """테스트마다 앱 데이터(저장된 로그인 토큰 포함)를 지우고 새로 실행한다.

    앞 테스트의 로그인 상태가 남으면 결과가 실행 순서에 따라 달라지기 때문.
    """
    driver.terminate_app(APP_PACKAGE)
    driver.execute_script("mobile: clearApp", {"appId": APP_PACKAGE})
    driver.activate_app(APP_PACKAGE)
    yield