from pages.base_page import BasePage, by_id


class HomePage(BasePage):
    SCREEN = by_id("home-screen")
    TITLE = by_id("home-title")
    FIND_COLOR = by_id("home-find-color")

    def is_loaded(self):
        return self.is_displayed(self.SCREEN)

    def tap_find_color(self):
        self.tap(self.FIND_COLOR)
