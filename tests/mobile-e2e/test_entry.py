from pages.base_page import by_id
from pages.home_page import HomePage
from pages.tab_bar import TABS, TabBar


def test_TC1_guest_launch(driver):
    """비로그인 상태로 앱을 실행하면 로고 화면 뒤 홈이 표시되고, 로그인 화면으로 가지 않는다."""
    home = HomePage(driver)
    home.wait_for_splash_to_finish()

    assert home.is_loaded()
    assert not home.is_displayed(by_id("login-email"), timeout=1)

    tab_bar = TabBar(driver)
    for label in TABS:
        assert tab_bar.is_tab_displayed(label)
        assert tab_bar.label_of(label) == label

def test_TC2_splash_screen(driver):
    """앱을 실행하면 화면 전체를 덮는 로고 화면이 잠깐 보인 뒤 홈 화면으로 넘어간다."""
    driver.update_settings({"waitForIdleTimeout": 0})  # 화면이 멈출 때까지 기다리지 않도록 설정(기본값 10초 -> 0)
    
    try:
        home = HomePage(driver)

        splash_rect = home.find(home.SPLASH).rect  # 가져온 요소(로고 화면)의 위치와 크기 (x, y, width, height)

        screen = driver.get_window_size() # 기기 화면의 전체 크기
        assert splash_rect["width"] == screen["width"]
        assert splash_rect["height"] == screen["height"]

        home.wait_for_splash_to_finish()
        assert home.is_loaded()
    finally:  # 테스트가 성공하든 실패하든 반드시 실행
        driver.update_settings({"waitForIdleTimeout": 10000})  # 설정 원복