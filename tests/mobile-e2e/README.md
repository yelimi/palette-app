# 모바일 E2E 테스트 (Appium)

Palette 모바일 앱(React Native, Expo)을 Android 에뮬레이터에서 실제 사용자처럼 조작하며 검증하는 테스트입니다.
테스트 케이스는 구글 시트의 "Appium 테스트 Category" 탭(TC1~TC70)을 기준으로 작성합니다.

---

## 1. Appium이 동작하는 방식

```
테스트 코드 (pytest)  →  Appium 서버  →  UiAutomator2 드라이버  →  에뮬레이터의 앱
   "로그인 버튼 눌러"       명령 전달        Android가 알아듣게 변환       실제로 탭
```

- **테스트 코드**: 화면 요소를 찾아서 누르고, 입력하고, 결과 화면을 확인합니다. Python과 pytest로 작성합니다.
- **Appium 서버**: 테스트 코드의 명령을 받아 기기에 전달하는 중계 서버입니다.
- **UiAutomator2 드라이버**: Android 기기를 조작하는 Appium 드라이버입니다. iOS는 XCUITest 드라이버를 씁니다.

---

## 2. 진행 순서

| 단계 | 내용 |
|------|------|
| 1. 테스트할 앱 준비 | `npx expo run:android`로 APK를 빌드해 에뮬레이터에 설치 |
| 2. testID 붙이기 | 테스트에서 누르거나 확인할 화면 요소에 이름표를 붙임 |
| 3. Appium Inspector로 확인 | 실행 중인 앱에서 요소의 ID와 구조를 확인 |
| 4. 테스트 코드 작성 | conftest, Page Object, 테스트 함수 |
| 5. CI 연결 | Jenkins에서 에뮬레이터를 띄우고 테스트 실행 |

### 왜 Expo Go가 아니라 APK로 테스트하나

Expo Go는 개발 중에 앱을 빠르게 띄워 보는 앱입니다. 그 안에서 테스트하면 Expo Go 자체 화면(로딩, 개발자 메뉴)이 끼어들어 테스트가 불안정해집니다.
또 앱스토어의 Expo Go는 최신 SDK 하나만 지원해서, 프로젝트의 SDK 버전(56)과 맞지 않으면 실행조차 되지 않습니다.
APK로 빌드하면 앱이 독립적으로 실행되어 실제 사용자 환경과 같아집니다.

---

## 3. 화면 요소 찾기 (testID)

테스트 코드가 "이메일 입력창", "로그인 버튼"을 안정적으로 찾으려면 각 요소에 고유한 이름표가 있어야 합니다.
화면 위치나 글자로 찾으면 디자인이나 문구가 조금만 바뀌어도 테스트가 깨집니다.

React Native에서 `testID="login-email"`처럼 붙이면, Android에서는 `resource-id`로 보입니다.

`AppiumBy.ID`는 쓰지 않습니다. Android에서 `AppiumBy.ID`는 앱 패키지명을 붙여 `com.anonymous.paletteapp:id/login-email`로 찾는데, React Native의 testID에는 패키지명이 없어서 요소를 찾지 못합니다. 대신 resource-id를 그대로 지정합니다.

```python
driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().resourceId("login-email")')
```

### testID 목록

| 화면 | testID |
|------|--------|
| 공통 | `splash-screen` (로고 화면) |
| 하단 탭 | `tab-home`, `tab-upload`, `tab-recommend`, `tab-cart`, `tab-my` |
| 홈 | `home-screen`, `home-title`, `home-find-color`, `home-palette-card`, `home-step` |
| 컬러 찾기 | `upload-screen`, `upload-title`, `upload-dropzone`, `upload-preview`, `upload-loading`, `upload-camera`, `upload-album` |
| 추천 | `recommend-empty`, `recommend-go-upload`, `recommend-screen`, `recommend-extracted-swatch`, `recommend-extracted-hex`, `recommend-color-{순서}`, `recommend-products-title`, `product-card-{순서}`, `product-card-name`, `product-card-price` |
| 상품 상세 | `product-detail-screen`, `product-detail-meta`, `product-detail-name`, `product-detail-price`, `product-detail-color`, `product-add-to-cart` |
| 장바구니 | `cart-screen`, `cart-item-{순서}`, `cart-item-name`, `cart-item-price`, `cart-item-remove-{순서}`, `cart-empty`, `cart-total-count`, `cart-total-price` |
| 마이 | `my-guest`, `my-login`, `my-register`, `my-greeting`, `my-recent`, `my-logout` |
| 로그인 | `login-back`, `login-email`, `login-password`, `login-submit`, `login-switch` |
| 회원가입 | `register-back`, `register-name`, `register-email`, `register-password`, `register-submit`, `register-switch` |

`{순서}`는 0부터 시작합니다. 예: 첫 번째 추천 색은 `recommend-color-0`, 두 번째 상품 카드는 `product-card-1`.

### Alert 창 찾기

로그인 안내 창, 오류 창 같은 Alert는 Android 기본 창이라 testID를 붙일 수 없습니다. Android가 정해 둔 ID로 찾습니다.

| 요소 | ID |
|------|-----|
| 제목 | `android:id/alertTitle` |
| 메시지 | `android:id/message` |
| 버튼 | `android:id/button1`, `button2`, `button3` |

로그인 안내 창의 버튼은 `button1` "로그인", `button2` "회원가입", `button3` "취소"입니다.

---

## 4. 테스트 코드 구조

```
tests/mobile-e2e/
├── conftest.py          Appium 연결, 테스트마다 앱 초기화
├── pages/               화면별 Page Object
│   ├── __init__.py          pages를 패키지로 인식시키는 빈 파일
│   ├── base_page.py         모든 화면의 공통 동작
│   ├── home_page.py         홈 화면
│   ├── tab_bar.py           하단 탭 바
│   └── ○○_page.py           그 밖의 화면별 Page Object
├── test_○○.py           기능별 테스트 (예: test_entry.py)
└── requirements.txt     테스트용 패키지
```

| 파일 | 역할 | 비유 |
|------|------|------|
| `conftest.py` | 앱에 연결하고 테스트마다 앱을 초기화 | 작업 준비 |
| `pages/base_page.py` | 모든 화면이 쓰는 동작: 찾기, 누르기, 입력, 기다리기 | 공구함 |
| `pages/○○_page.py` | 화면에 어떤 요소가 있고 무엇을 할 수 있는지 | 방 도면 |
| `test_○○.py` | 시트의 케이스를 코드로 확인 | 작업 지시서 |

실행 흐름은 다음과 같습니다.

```
pytest 시작
 └ driver: Appium 연결 (전체에서 1번)
    ├ fresh_app: 앱 종료 → 데이터 삭제 → 실행  →  테스트 1
    ├ fresh_app: 앱 종료 → 데이터 삭제 → 실행  →  테스트 2
    └ ...
 └ driver: 연결 종료
```

### conftest.py

pytest가 테스트 전에 자동으로 읽는 파일입니다. 여기에 정의한 fixture(테스트 준비물)는 import 없이 같은 폴더의 모든 테스트에서 쓸 수 있습니다.

**설정값**

| 상수 | 뜻 | 기본값 | 바꾸는 방법 |
|------|-----|--------|-------------|
| `APP_PACKAGE` | 테스트할 앱 | `com.anonymous.paletteapp` | 고정값 (앱 빌드 때 정해짐) |
| `APPIUM_URL` | Appium 서버 주소 | `http://127.0.0.1:4723` | 환경 변수 `APPIUM_URL` |
| `DEVICE_NAME` | 테스트할 기기 | `emulator-5554` | 환경 변수 `ANDROID_DEVICE` |

- 기본값은 "내 Mac에서 에뮬레이터 하나, Appium 기본 포트로 테스트할 때" 맞는 값입니다.
  `127.0.0.1`은 같은 컴퓨터, `4723`은 Appium 기본 포트, `emulator-5554`는 처음 켠 에뮬레이터의 이름입니다.
- `os.environ.get(이름, 기본값)`은 환경 변수가 있으면 그 값을, 없으면 기본값을 씁니다. Jenkins처럼 환경이 다를 때 코드를 고치지 않고 바꿀 수 있습니다(API 테스트의 `TEST_DATABASE_URL`과 같은 방식).

**`driver` fixture: Appium 연결**

| 설정 | 값 | 의미 |
|------|-----|------|
| `platform_name` | `Android` | 플랫폼 |
| `device_name` | `DEVICE_NAME` | 테스트할 기기 |
| `app_package` | `APP_PACKAGE` | 테스트할 앱 |
| `app_activity` | `.MainActivity` | 앱을 열 때 실행할 화면. React Native 앱은 보통 이 화면 하나 |
| `no_reset` | `True` | Appium이 연결할 때 앱 데이터를 지우지 않음 (초기화는 `fresh_app`에서 직접) |
| `auto_grant_permissions` | `True` | 갤러리, 카메라 권한 자동 허용. 권한 거부 테스트(TC25~26)는 따로 설정 |
| `new_command_timeout` | `300` | 명령이 300초 동안 없으면 세션 종료. 디버깅 중 연결이 끊기지 않게 늘림 |

- `scope="session"`: 연결은 전체 테스트에서 한 번만 만듭니다. 연결에 몇 초씩 걸리기 때문입니다(기본값 `function`은 테스트마다 새로 만듦).
- `webdriver.Remote(...)`: 실제로 연결하는 줄입니다. 테스트 코드가 기기를 직접 조작하지 않고 Appium 서버를 거치기 때문에 "Remote"입니다.
- `yield`: 연결을 테스트에 넘겨주고 멈췄다가, 모든 테스트가 끝나면 다음 줄(`quit()`)을 실행해 연결을 닫습니다.

**`fresh_app` fixture: 테스트마다 앱 초기화**

- `autouse=True`: 테스트 함수가 인자로 적지 않아도 모든 테스트 전에 자동으로 실행됩니다.
- 앱 종료(`terminate_app`) → 앱 데이터 삭제(`mobile: clearApp`, 저장된 로그인 토큰 포함) → 앱 실행(`activate_app`)
- 각 테스트가 항상 "앱을 처음 설치한 상태(비로그인)"에서 시작합니다. 앞 테스트의 로그인 상태가 남으면 결과가 실행 순서에 따라 달라지기 때문입니다.
- `clearApp`처럼 기본 메서드가 없는 Android 전용 명령은 `execute_script("mobile: ...")`로 실행합니다.

### pages/base_page.py

모든 Page Object가 상속하는 부모 클래스입니다. 특정 화면이 아니라 "화면을 다룰 때 늘 하는 동작"을 모읍니다.

**`by_id(test_id)`**

- testID를 넣으면 `(찾는 방법, 찾을 값)` 한 쌍을 돌려줍니다. `UiSelector().resourceId(...)`로 resource-id를 그대로 찾습니다(3절 참고).
- **클래스 밖에 있는 이유**: Page Object의 요소 상수(`SCREEN = by_id("home-screen")`)는 클래스를 정의할 때 바로 만들어지는데, 이때는 아직 객체(`self`)가 없습니다. 또 `by_id`는 앱 연결(`self.driver`)이 필요 없는 함수라 클래스 밖에 두는 것이 자연스럽습니다.

**`BasePage` 메서드**

| 이름 | 하는 일 |
|------|---------|
| `SPLASH` | 로고 화면 locator. 모든 화면에서 쓰도록 부모 클래스에 둠 |
| `__init__(driver)` | `HomePage(driver)`처럼 만들 때 넘긴 driver를 `self.driver`에 저장 |
| `_wait(timeout)` | 최대 timeout초 기다리는 도구(`WebDriverWait`)를 만들어 돌려줌 |
| `find(locator)` | 요소가 보일 때까지 기다렸다가 돌려줌 |
| `tap(locator)` | 요소를 누를 수 있을 때까지 기다렸다가 누름 |
| `type(locator, text)` | 입력창을 찾아 비우고 입력 |
| `text_of(locator)` | 요소의 글자를 읽음 |
| `is_displayed(locator, timeout)` | 보이면 `True`, 기다려도 안 보이면 `False` |
| `wait_until_gone(locator)` | 요소가 사라질 때까지 기다림 |
| `wait_for_splash_to_finish()` | 로고 화면이 사라질 때까지 기다림 |

```
_wait ─┬─ find ─┬─ type
       │        ├─ text_of
       │        └─ is_displayed
       ├─ tap
       └─ wait_until_gone ── wait_for_splash_to_finish
```

**`_wait`의 목적: 화면이 준비될 때까지 기다리기**

앱은 로고 화면, 서버 응답, 화면 전환 때문에 요소가 조금 늦게 나타납니다. Appium은 기본적으로 기다리지 않아서, 그 순간 요소가 없으면 바로 실패합니다.
`_wait`가 만드는 `WebDriverWait`는 "조건이 될 때까지 최대 ○초 기다리기"를 해 줍니다. 조건이 되면 바로 다음으로 넘어가므로, 고정 시간(`sleep`)보다 빠르고 안정적입니다.

- `_wait` 자체는 기다리지 않고 기다리는 도구를 만들어 돌려줍니다. 실제로 기다리는 것은 `.until(조건)`을 붙였을 때입니다.
- `find`, `tap`, `wait_until_gone`이 모두 기다리기가 필요해서 한 곳으로 모았습니다. 기다리는 방식을 바꿀 때 `_wait`만 고치면 됩니다.
- 이름 앞의 `_`는 "클래스 안에서만 쓰는 함수"라는 파이썬 관례입니다. 테스트 코드는 `find`, `tap` 같은 메서드만 씁니다.

**기타**

- `find`는 "존재"(`presence`)가 아니라 "보임"(`visibility`)으로 기다립니다. 화면에 있어도 아직 보이지 않는 요소를 누르면 실패하기 때문입니다.
- "보이지 않는지" 확인할 때는 `is_displayed(..., timeout=1)`처럼 짧게 넘깁니다. 기본값(10초)을 쓰면 정상일 때마다 10초를 다 기다립니다.

### pages/○○_page.py: Page Object

화면 하나를 클래스 하나로 만들고, "이 화면에 어떤 요소가 있고 무엇을 할 수 있는지"를 모아 둡니다. `BasePage`를 상속해 공통 동작을 그대로 씁니다.

```python
class HomePage(BasePage):
    SCREEN = by_id("home-screen")            # 요소를 어떻게 찾는지 (대문자 상수)
    FIND_COLOR = by_id("home-find-color")

    def is_loaded(self):                     # 이 화면에서 확인할 수 있는 것
        return self.is_displayed(self.SCREEN)

    def tap_find_color(self):                # 이 화면에서 할 수 있는 동작
        self.tap(self.FIND_COLOR)
```

```python
home = HomePage(driver)                      # 테스트에서는 이렇게 씀
assert home.is_loaded()
home.tap_find_color()
```

- 요소 상수에는 요소 자체가 아니라 "찾는 방법"이 들어갑니다. 실제로 찾는 것은 메서드가 불릴 때라서, 화면이 아직 뜨지 않았어도 오류가 나지 않습니다.
- 테스트 코드에는 무엇을 하는지만 남아서 시트의 테스트 단계와 거의 같은 문장이 됩니다.
- 버튼의 testID가 바뀌어도 그 버튼을 쓰는 테스트가 몇 개든 Page Object 한 곳만 고치면 됩니다.
- 하단 탭 바처럼 여러 화면에 공통으로 있는 부분은 별도 클래스로 뺍니다.

### pages/home_page.py

홈 화면 Page Object입니다.

| 이름 | 내용 |
|------|------|
| `SCREEN` | 홈 화면 전체 (`home-screen`) |
| `TITLE` | "사진 한 장으로 나에게 어울리는 색 찾기" 문구 (`home-title`) |
| `FIND_COLOR` | "사진으로 색 찾기" 버튼 (`home-find-color`) |
| `is_loaded()` | 홈 화면이 보이는지. `BasePage.is_displayed`에 `SCREEN`을 넘김 |
| `tap_find_color()` | "사진으로 색 찾기" 버튼 누르기. `BasePage.tap`이 누를 수 있을 때까지 기다렸다가 누름 |

### pages/tab_bar.py

하단 탭 바 Page Object입니다. 하단 탭 바는 특정 화면이 아니라 모든 화면 아래에 있어서 화면 파일과 따로 만들었습니다.
다른 테스트에서도 `TabBar(driver).go("마이")` 한 줄로 탭을 옮길 수 있습니다.

| 이름 | 내용 |
|------|------|
| `TABS` | 탭 이름과 testID 대응표 (`"홈": "tab-home"` 등). 화면에 보이는 순서대로 적어서 `for label in TABS:`로 순서대로 확인할 수 있음 |
| `is_tab_displayed(label)` | 탭 버튼이 보이는지. `TABS[label]`로 testID를 찾아 `by_id`로 감싼 뒤 `is_displayed`에 넘김 |
| `label_of(label)` | 탭 버튼 안에 표시된 글자를 읽음 |
| `go(label)` | 탭 누르기 |

- `TABS`를 클래스 밖에 둔 이유: 테스트 코드에서도 `from pages.tab_bar import TABS`로 가져다 쓰기 위해서입니다.
- 테스트에서 testID 대신 화면에 보이는 이름("장바구니")으로 탭을 다루므로, 시트의 테스트 단계("하단 '장바구니' 탭")와 표현이 같아집니다.
- `label_of`는 탭 버튼 안에 아이콘과 글자가 같이 있어서 XPath로 "그 탭 안에서 글자가 `label`인 요소"를 찾습니다.
  `//*[@resource-id="tab-cart"]//*[@text="장바구니"]`: resource-id가 `tab-cart`인 요소 안의, 글자가 "장바구니"인 요소

### test_○○.py: 실제 테스트

- 시트의 케이스 하나가 테스트 함수 하나입니다. 함수 이름은 `test_`로 시작해야 pytest가 인식하고, TC 번호를 넣어 시트와 연결합니다(API 테스트와 같은 방식). 예: `test_TC1_launch_without_login_shows_home`
- 테스트 함수가 인자로 `driver`를 받으면 `conftest.py`의 fixture가 들어옵니다. 실행 전에 `fresh_app`이 앱을 비로그인 상태로 초기화합니다.
- 시트의 기대 결과를 하나씩 `assert`로 확인합니다. 케이스별 단계와 기대 결과는 시트에, 무엇을 확인하는지는 함수 이름과 docstring에 둡니다.

### 파일 이름 규칙

- 테스트 파일은 `test_`로 시작해야 pytest가 찾습니다. 시트의 Category별로 묶습니다. 예: `test_entry.py`(앱 진입), `test_login.py`, `test_cart.py`
- Page Object는 `pages/화면_page.py`로 만듭니다. 테스트 파일은 `pages/`가 아니라 `conftest.py`와 같은 폴더에 둡니다.
- 특정 케이스만 실행: `tests/mobile-e2e/.venv/bin/pytest tests/mobile-e2e -k TC1 -v`

---

## 5. 작성 순서와 자동화 범위

| 순서 | 케이스 | 이유 |
|------|--------|------|
| 1 | 화면 이동: TC1~3, TC61~62, TC67, TC69~70 | 누르고 확인만 해서 패턴을 익히기 좋음 |
| 2 | 로그인·회원가입: TC4~11, TC13~20, TC63~66 | 입력과 Alert 확인 |
| 3 | 사진·추천·상품·장바구니: TC24~28, TC30~31, TC33~50 | 테스트 이미지를 에뮬레이터에 넣는 준비가 필요 |
| 4 | 세션·사용자 흐름: TC23, TC51~54, TC56~60 | 앞에서 만든 Page Object를 조합 |

### 자동화하지 않거나 나중에 할 케이스

자동화 비용에 비해 얻는 것이 적은 케이스는 수동 테스트로 남깁니다.

| 케이스 | 이유 |
|--------|------|
| TC29 | 카메라 촬영이 필요함 |
| TC12, TC21, TC32, TC40 | 네트워크 지연을 만들어야 함 |
| TC53 | 서버 설정(SECRET_KEY) 변경이 필요함 |
| TC55 | 작은 화면 에뮬레이터가 따로 필요함 |

### 알려진 결함을 재현하는 케이스

아래 케이스는 앱에 알려진 결함이 있어 실패하는 것이 정상입니다. 결함이 고쳐지면 통과하도록, 기대 결과는 올바른 동작 기준으로 작성합니다.

| 케이스 | 결함 |
|--------|------|
| TC14~16 | 로그인 실패 시 안내 없이 무반응 |
| TC32 | 분석 중 다른 이미지를 고르면 이전 결과가 섞일 수 있음 |
| TC43 | 상품 정보를 못 불러오면 빈 화면만 남음 |
| TC44 | 상품 상세에 뒤로가기 버튼이 없음 |
| TC51 | 로그아웃해도 서버 토큰이 유효함 |

---

## 6. 환경 준비

| 항목 | 내용 |
|------|------|
| Android Studio | Device Manager로 에뮬레이터(Pixel_8, Android API 37) 실행 |
| Android SDK | `~/Library/Android/sdk`, 환경 변수 `ANDROID_HOME` |
| Java | 17 |
| Appium | 3.x, UiAutomator2 드라이버, Inspector 플러그인 |

### 테스트용 가상환경

모바일 테스트는 서버 코드를 불러오지 않고 앱 화면만 조작하므로, 서버용 `backend/venv`와 분리한 가상환경을 씁니다.

```bash
python3.11 -m venv tests/mobile-e2e/.venv
tests/mobile-e2e/.venv/bin/pip install -r tests/mobile-e2e/requirements.txt
```

### 앱 실행

```bash
# 1. 백엔드 (휴대폰·에뮬레이터에서 접속할 수 있게 0.0.0.0으로)
cd backend && ./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000

# 2. APK 빌드와 설치 (처음 한 번, 네이티브 설정이 바뀔 때)
cd mobile && npx expo run:android

# 3. 이후에는 Metro만 띄우고 에뮬레이터에서 앱 실행
cd mobile && npx expo start --dev-client
```

### 테스트 실행

자동 테스트는 release 빌드로 합니다. debug 빌드는 실행할 때마다 Metro에서 코드를 받아오고, 앱 데이터를 지우면 Expo 개발자 메뉴 안내 창이 떠서 테스트를 막습니다. release 빌드는 코드가 APK 안에 들어 있어 혼자 실행됩니다.

```bash
# 1. release APK 빌드와 설치 (앱 코드가 바뀔 때마다)
cd mobile && npx expo run:android --variant release --no-bundler

# 2. Appium 서버
appium --port 4723

# 3. 테스트 (저장소 루트에서)
tests/mobile-e2e/.venv/bin/pytest tests/mobile-e2e -v
```

에뮬레이터를 켠 뒤 처음 실행할 때는 Appium이 에뮬레이터에 UiAutomator2 서버를 설치하느라 1분 가까이 걸립니다. 그다음부터는 테스트 하나에 10초 안팎입니다.

로컬에서는 `mobile/app.json`의 `extra.apiBaseUrl`에 Mac의 내부망 주소(예: `http://172.30.1.56:8000`)를 넣어야 합니다. Wi-Fi가 바뀌면 주소도 바뀌므로 `ipconfig getifaddr en0`으로 확인합니다. 이 값은 커밋하지 않습니다.

---

## 7. 문제 해결 기록

| 증상 | 원인 | 해결 |
|------|------|------|
| Expo Go에서 "SDK 버전" 오류 | 휴대폰의 Expo Go는 SDK 57만 지원, 프로젝트는 56 | APK로 빌드해 에뮬레이터에서 실행 |
| Gradle 빌드 실패: `Field 'version' is required ... Publication` | `@expo/vector-icons`, `expo-router`가 요구하는 `expo-font`를 npm이 최신(58)으로 설치. SDK 56 빌드 도구가 58의 설정 형식을 읽지 못함 | `npx expo install expo-font`로 SDK 56 버전(~56.0.7)을 직접 의존성으로 고정 |
| 로고가 화면 위쪽에 뜨고 헤더·탭 바가 겹쳐 보임 | Android에서 로고 화면이 화면 전체 크기를 받지 못하고, elevation이 높은 헤더·탭 바가 위에 그려짐 | 로고 화면을 창 크기로 지정하고 elevation을 가장 높게 설정 |
| 탭 글자가 하단 시스템 바에 가려짐 | 탭 바 높이를 고정해서 시스템 바 공간을 확보하지 못함 | 고정 높이 제거 |
| 코드를 고쳐도 앱에 반영되지 않음 | Metro가 CI 모드(`CI=1`)로 실행되어 변경 감지가 꺼짐 | `CI` 없이 Metro 다시 실행 |
| Appium이 testID 요소를 찾지 못함 | `AppiumBy.ID`가 패키지명을 붙여 `com.anonymous.paletteapp:id/...`로 찾는데, React Native testID에는 패키지명이 없음 | `UiSelector().resourceId(...)`로 resource-id를 그대로 지정 |
| 앱이 서버에 요청을 보내지 못함 (`[object Object]/auth/login`) | `app.json`의 `apiBaseUrl: null`이 앱에는 빈 객체로 전달되고, 앱 코드가 이를 주소로 사용 | 알려진 결함으로 기록 예정. 로컬에서는 `apiBaseUrl`에 주소를 넣어 우회 |
