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

`AppiumBy.ID`는 쓰지 않습니다. Android에서 `AppiumBy.ID`는 앱 패키지명을 붙여 `com.anonymous.paletteapp:id/login-email`로 찾는데, React Native의 testID에는 패키지명이 없어서 요소를 찾지 못합니다. 대신 resource-id를 그대로 지정합니다. `pages/base_page.py`의 `by_id()`가 이 locator를 만들어 줍니다.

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
│   ├── base_page.py         공통 동작 (찾기, 누르기, 입력, 기다리기)
│   ├── tab_bar.py           하단 탭 바
│   └── home_page.py         홈 화면
├── test_entry.py        앱 진입 테스트 (TC1)
└── requirements.txt     테스트용 패키지
```

실행 흐름은 다음과 같습니다.

```
Appium 서버 켜기 → pytest 실행 → conftest가 앱 초기화 → 테스트 함수 → Page Object → 결과
```

### conftest.py

pytest가 테스트 전에 자동으로 읽는 설정 파일입니다. 테스트에 필요한 준비물(fixture)을 정의합니다.

**`driver` fixture: Appium 연결**

- **capabilities**: "어떤 기기에서, 어떤 앱을, 어떤 드라이버로" 테스트할지 Appium 서버에 알려 주는 설정입니다.

  | 설정 | 값 | 의미 |
  |------|-----|------|
  | `device_name` | `emulator-5554` | 테스트할 기기 (환경 변수 `ANDROID_DEVICE`로 변경 가능) |
  | `app_package` | `com.anonymous.paletteapp` | 테스트할 앱 |
  | `app_activity` | `.MainActivity` | 앱을 열 때 실행할 화면 |
  | `no_reset` | `True` | Appium이 앱을 초기화하지 않음 (초기화는 `fresh_app`에서 직접 함) |
  | `auto_grant_permissions` | `True` | 갤러리, 카메라 권한을 자동 허용. 권한 거부 테스트(TC25~26)는 따로 설정 |

- **`scope="session"`**: 연결은 전체 테스트에서 한 번만 만들어 재사용합니다. 연결에 몇 초씩 걸려서 테스트마다 새로 연결하면 느려집니다.
- 테스트 함수가 `driver`를 인자로 받기만 하면 연결과 종료는 pytest가 처리합니다. API 테스트의 `client` fixture와 같은 개념입니다.

**`fresh_app` fixture: 테스트마다 앱 초기화**

- `autouse=True`라서 모든 테스트 전에 자동으로 실행됩니다.
- 앱 종료 → 앱 데이터 삭제(로그인 토큰 포함) → 앱 실행 순서로 진행합니다.
- 각 테스트가 항상 "앱을 처음 설치한 상태"에서 시작합니다. 앞 테스트의 로그인 상태가 남으면 결과가 실행 순서에 따라 달라지기 때문입니다.

### pages/base_page.py

모든 화면이 함께 쓰는 동작을 모은 부모 클래스입니다.

| 이름 | 하는 일 |
|------|---------|
| `by_id(test_id)` | testID로 요소를 찾는 locator를 만듦. 찾는 방법과 찾을 값을 한 쌍으로 묶음 |
| `find(locator)` | 요소가 화면에 보일 때까지 최대 10초 기다린 뒤 돌려줌 |
| `tap(locator)` | 요소를 누를 수 있을 때까지 기다린 뒤 누름 |
| `type(locator, text)` | 입력창을 비우고 글자를 입력 |
| `text_of(locator)` | 요소의 글자를 읽음 |
| `is_displayed(locator)` | 기다려도 안 보이면 오류 대신 `False`. "로그인 화면이 안 뜨는지" 같은 확인에 씀 |
| `wait_until_gone(locator)` | 요소가 사라질 때까지 기다림 |
| `wait_for_splash_to_finish()` | 로고 화면이 사라질 때까지 기다림 |

**기다리기를 공통으로 두는 이유**

모바일 테스트가 가끔 실패하는(flaky) 가장 흔한 원인은 화면이 뜨기 전에 요소를 누르는 것입니다.
모든 동작이 `WebDriverWait`로 요소가 준비될 때까지 기다립니다. 화면이 1초 만에 뜨면 1초만 기다리고 바로 진행합니다.
`sleep(5)`처럼 고정 시간을 쓰면 느릴 때는 실패하고 빠를 때는 시간을 낭비합니다.

**공통 기능을 한 곳에 두는 이유**

처음 TC1을 실행했을 때 `AppiumBy.ID`로는 요소를 찾지 못해 실패했습니다(7. 문제 해결 기록 참고).
모든 Page Object가 `by_id()`를 쓰기 때문에, 이 함수 하나만 고쳐서 전체를 해결했습니다.

### pages/tab_bar.py, pages/home_page.py: Page Object

화면 하나를 클래스 하나로 만들고, "이 화면에 어떤 요소가 있고 무엇을 할 수 있는지"를 모아 둡니다.

```python
class HomePage(BasePage):
    SCREEN = by_id("home-screen")           # 요소를 어떻게 찾는지
    FIND_COLOR = by_id("home-find-color")

    def tap_find_color(self):               # 이 화면에서 할 수 있는 동작
        self.tap(self.FIND_COLOR)
```

- 테스트 코드에는 `home.tap_find_color()`처럼 무엇을 하는지만 남습니다.
- 화면이 바뀌면 `pages/`만 고치고 테스트 코드는 그대로 둡니다.
- **TabBar**: 하단 탭 바는 모든 화면에 있어서 따로 뺐습니다. `TabBar(driver).go("장바구니")` 한 줄로 탭을 옮깁니다.
  `label_of()`는 탭 버튼 안에 실제로 보이는 글자를 읽습니다. 탭 ID만 확인하면 글자가 잘못 나와도 통과해 버리기 때문입니다.

### test_entry.py: 실제 테스트

시트의 케이스 하나가 테스트 함수 하나입니다. 함수 이름에 TC 번호를 넣어 시트와 코드를 바로 연결합니다(API 테스트와 같은 방식).

TC1은 시트의 기대 결과를 하나씩 확인합니다.

| 기대 결과 | 확인하는 코드 |
|-----------|---------------|
| 로고 화면 뒤 홈 화면 표시 | `wait_for_splash_to_finish()` 후 `is_loaded()` |
| 로그인 화면으로 이동하지 않음 | `login-email`이 1초 안에 보이지 않는지 |
| 하단 탭 5개가 이름과 함께 표시 | 탭마다 버튼이 보이는지, 버튼 안 글자가 맞는지 |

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
| Appium이 testID 요소를 찾지 못함 | `AppiumBy.ID`가 패키지명을 붙여 `com.anonymous.paletteapp:id/...`로 찾는데, React Native testID에는 패키지명이 없음 | `UiSelector().resourceId(...)`로 resource-id를 그대로 지정 (`by_id()`) |
| 앱이 서버에 요청을 보내지 못함 (`[object Object]/auth/login`) | `app.json`의 `apiBaseUrl: null`이 앱에는 빈 객체로 전달되고, 앱 코드가 이를 주소로 사용 | 알려진 결함으로 기록 예정. 로컬에서는 `apiBaseUrl`에 주소를 넣어 우회 |
