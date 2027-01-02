from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage, by_id

class HomePage(BasePage):
    SCREEN = by_id("home-screen")
    TITLE = by_id("home-title")
    FIND_COLOR = by_id("home-find-color")
    PALETTE_CARD = by_id("home-palette-card")

    # testID가 없는 글자는 화면에 보이는 글자로 찾음
    FIND_COLOR_LABEL = (AppiumBy.XPATH,'//*[@resource-id="home-find-color"]//*[@text="사진으로 색 찾기"]')
    PALETTE_SECTION_TITLE = (AppiumBy.XPATH, '//*[@text="오늘의 컬러 조합"]')

    def is_loaded(self):
        return self.is_displayed(self.SCREEN)

    def tap_find_color(self):
        self.tap(self.FIND_COLOR)