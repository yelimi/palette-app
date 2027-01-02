from pages.base_page import BasePage, by_id

class UploadPage(BasePage):
    SCREEN = by_id("upload-screen")  # 컬러 찾기 화면 전체

    def is_loaded(self):
        return self.is_displayed(self.SCREEN)