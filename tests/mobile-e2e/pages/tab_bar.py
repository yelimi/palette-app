from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage, by_id

# 화면에 보이는 순서대로
TABS = {
    "홈": "tab-home",
    "컬러 찾기": "tab-upload",
    "추천": "tab-recommend",
    "장바구니": "tab-cart",
    "마이": "tab-my",
}


class TabBar(BasePage):
    """하단 탭 바. 모든 화면에서 공통으로 쓴다."""

    def is_tab_displayed(self, label):
        return self.is_displayed(by_id(TABS[label]))

    def label_of(self, label):
        """탭 버튼 안에 실제로 표시된 글자를 읽는다."""
        xpath = f'//*[@resource-id="{TABS[label]}"]//*[@text="{label}"]'
        return self.text_of((AppiumBy.XPATH, xpath))

    def go(self, label): # 해당 탭 누르기
        self.tap(by_id(TABS[label]))