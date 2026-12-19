from appium.webdriver.common.appiumby import AppiumBy  # 요소 찾는 방법의 종류
from selenium.common.exceptions import TimeoutException # 기다리다가 시간 다 되면 나는 오류
from selenium.webdriver.support import expected_conditions as EC # 기다림 조건 모음 (보일 때까지, 사라질 때까지 등)
from selenium.webdriver.support.ui import WebDriverWait # 조건이 될 때까지 기다려 주는 도구

DEFAULT_TIMEOUT = 10


def by_id(test_id):
    """앱의 testID로 요소를 찾는 locator. Android에서는 testID가 resource-id로 노출된다.

    AppiumBy.ID는 앱 패키지명을 붙여 "com.anonymous.paletteapp:id/..."로 찾는데,
    React Native의 testID에는 패키지명이 없어서 찾지 못한다. 그래서 resource-id를 그대로 지정한다.
    """
    return (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().resourceId("{test_id}")')


class BasePage:
    """모든 화면이 함께 쓰는 동작. 고정 시간(sleep) 대신 요소가 준비될 때까지 기다린다."""

    SPLASH = by_id("splash-screen") # 로고 화면의 locator. 모든 화면에서 쓸 수 있게 부모 클래스에 둠.

    def __init__(self, driver): # driver 넘기면 self.driver에 저장. 다른 메서드는 이걸로 앱 조작.
        self.driver = driver

    def _wait(self, timeout): # _ 는 클래스 안에서만 쓰는 함수
        return WebDriverWait(self.driver, timeout) # 화면이 준비될 때까지 기다림

    def find(self, locator, timeout=DEFAULT_TIMEOUT): 
        return self._wait(timeout).until(EC.visibility_of_element_located(locator)) # 요소가 화면에 보일 때까지 기다렸다가 요소를 돌려줌

    def tap(self, locator, timeout=DEFAULT_TIMEOUT):
        self._wait(timeout).until(EC.element_to_be_clickable(locator)).click() # 요소가 누를 수 있는 상태가 될 때까지 기다렸다가 누름

    def type(self, locator, text, timeout=DEFAULT_TIMEOUT):
        element = self.find(locator, timeout) # 입력창을 찾아서
        element.clear() # 기존 내용을 지우고
        element.send_keys(text) # 입력

    def text_of(self, locator, timeout=DEFAULT_TIMEOUT): # 요소의 글자를 읽음
        return self.find(locator, timeout).text

    def is_displayed(self, locator, timeout=DEFAULT_TIMEOUT): 
        try:
            self.find(locator, timeout)
            return True
        except TimeoutException:
            return False

    def wait_until_gone(self, locator, timeout=DEFAULT_TIMEOUT): # 요소가 사라질 때까지 기다림(로딩 표시, 로고 화면 끝나기 기다릴 때)
        self._wait(timeout).until(EC.invisibility_of_element_located(locator))

    def wait_for_splash_to_finish(self, timeout=DEFAULT_TIMEOUT): # 로고 화면(splash)이 사라질 때까지 기다림
        self.wait_until_gone(self.SPLASH, timeout)
