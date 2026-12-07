from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DEFAULT_TIMEOUT = 10


def by_id(test_id):
    """앱의 testID로 요소를 찾는 locator. Android에서는 testID가 resource-id로 노출된다.

    AppiumBy.ID는 앱 패키지명을 붙여 "com.anonymous.paletteapp:id/..."로 찾는데,
    React Native의 testID에는 패키지명이 없어서 찾지 못한다. 그래서 resource-id를 그대로 지정한다.
    """
    return (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().resourceId("{test_id}")')


class BasePage:
    """모든 화면이 함께 쓰는 동작. 고정 시간(sleep) 대신 요소가 준비될 때까지 기다린다."""

    SPLASH = by_id("splash-screen")

    def __init__(self, driver):
        self.driver = driver

    def _wait(self, timeout):
        return WebDriverWait(self.driver, timeout)

    def find(self, locator, timeout=DEFAULT_TIMEOUT):
        return self._wait(timeout).until(EC.visibility_of_element_located(locator))

    def tap(self, locator, timeout=DEFAULT_TIMEOUT):
        self._wait(timeout).until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text, timeout=DEFAULT_TIMEOUT):
        element = self.find(locator, timeout)
        element.clear()
        element.send_keys(text)

    def text_of(self, locator, timeout=DEFAULT_TIMEOUT):
        return self.find(locator, timeout).text

    def is_displayed(self, locator, timeout=DEFAULT_TIMEOUT):
        try:
            self.find(locator, timeout)
            return True
        except TimeoutException:
            return False

    def wait_until_gone(self, locator, timeout=DEFAULT_TIMEOUT):
        self._wait(timeout).until(EC.invisibility_of_element_located(locator))

    def wait_for_splash_to_finish(self, timeout=DEFAULT_TIMEOUT):
        self.wait_until_gone(self.SPLASH, timeout)
