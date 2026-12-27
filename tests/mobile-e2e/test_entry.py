from pages.base_page import by_id
from pages.home_page import HomePage
from pages.tab_bar import TABS, TabBar


def test_TC1_launch_without_login_shows_home(driver):
    """비로그인 상태로 앱을 실행하면 로고 화면 뒤 홈이 표시되고, 로그인 화면으로 가지 않는다."""
    home = HomePage(driver)
    home.wait_for_splash_to_finish()

    assert home.is_loaded()
    assert not home.is_displayed(by_id("login-email"), timeout=1)

    tab_bar = TabBar(driver)
    for label in TABS:
        assert tab_bar.is_tab_displayed(label)
        assert tab_bar.label_of(label) == label