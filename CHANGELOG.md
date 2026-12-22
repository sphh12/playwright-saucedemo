# Changelog

프로젝트의 주요 변경 이력을 이 파일 하나에서 관리한다.

- 형식: [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/) 기반 — **최신 항목이 위**(역순), 항목 분류는 `### Added` / `### Changed` / `### Fixed`.
- 할 일은 상단 `## Todo` 에서 관리한다 (구 `Todo.md` 통합). 배포 버전을 찍지 않는 저장소라 Keep a Changelog 의 `[Unreleased]` 대신 용도를 그대로 드러내는 이름을 쓴다.
- 오래된 이력(3~6개월 경과)은 `archive/CHANGELOG-<범위>.md` 로 분리한다 — 현재 아카이브 없음.

## Todo

아직 하지 않은 작업 (우선순위순). 완료하면 이 목록에서 빼고 아래 날짜 섹션에 기록한다.

- [ ] **CI 시크릿/브라우저 매트릭스**: GitHub Actions에 chromium 외 firefox/webkit 매트릭스 확장, 필요 시 계정 시크릿 주입.
- [ ] **추가 시나리오**: problem_user / performance_glitch_user 계정 케이스, 상세 페이지 상품별(6종) 파라미터라이즈, 결제 실패/경계값 확장.
- [ ] **병렬 실행 튜닝**: `pytest -n auto`(xdist) 동작/세션 storage_state 상호작용 점검.

## 2026-12-23

### Changed
- `teams_card.py`: 4개 저장소가 같은 파일을 쓴다.
  - 「이미 실행 중」 판단에서 테스트가 이미 끝난 실행은 뺐다 — 뒤 잡이 도는 몇십 초 동안 온 새 요청이 결과 카드 없이 건너뛰어지지 않게 한다.
  - 「시작하지 못함」 카드(`not-started` 명령)를 더했다. iOS 저장소에서만 부른다.

## 2026-12-22

### Added
- **Teams 카드의 「재실행 - 실패만」** — 결과 카드에 실패한 테스트만 다시 돌리는 버튼이 나온다.
  - Teams 요청 · 정기 실행이 실패하면 실패한 테스트의 이름을 `failed-tests.json` 으로 모아 아티팩트 `teams-failed-tests`(보관 7일)로 올린다. 만들거나 올리지 못하면 「실패만」 버튼이 빠질 뿐 잡 결과는 그대로다.
  - 버튼을 누르면 확인을 통과한 목록(`failed-items.txt`)만 돌린다 — `python -m pytest --reruns 2 @failed-items.txt`. 목록을 쓸 수 없으면 전체를 돌리지 않고 「실패 목록 없음」 카드를 보낸다(카드를 못 보내면 테스트 잡이 실패로 끝난다).
  - 그 밖의 실행(정기 · push · 수동 · 「재실행 - 전체」)의 테스트 명령은 그대로다.
  - 받은 목록은 확인하기 전이라 작업 폴더 밖(`runner.temp`)에 푼다. `duplicate-check` 의 받기 단계는 잡 제한(5분)을 넘지 않게 1분에서 끊는다.
  - `failed-items.txt` · `failed-tests.json` 은 `.gitignore` 에 넣었다 — 커밋되면 정기 · push 실행도 그 목록만 돌기 때문이다.
- **Teams 카드의 「재실행 - 전체」 요청 받기** — 통과가 아닌 결과 카드에 「재실행 - 전체」 버튼을 넣고, 버튼이 보낸 `repository_dispatch` 요청(`mode` · `run_id`)을 받아 전체 테스트를 다시 돌린다.
  - 시작할 때 「재실행 시작」 카드를 보내고, 실행 제목(`[Teams] Regression Test - 전체`)과 결과 카드의 제목 · 정보 줄에 재실행 종류를 적는다. 버튼이 있던 카드의 실행이 아직 끝나지 않았어도 그 실행에는 막히지 않는다.
  - `duplicate-check` 의 건너뛰기 기준을 카드 파일이 있는지에서 스크립트의 판단(이미 실행 중 · 실패 목록 없음)으로 바꿨다. 「재실행 시작」 카드도 파일이 생기지만 테스트는 돌아야 하기 때문이다.
  - 테스트 잡의 토큰 권한을 `actions: read` · `contents: read` 로 정했다(다른 실행의 실패 목록을 받는 데 필요). 버튼이 보낸 값은 환경 변수로만 받는다.
  - `teams_card.py`: 버튼에서 온 값(실행 번호 · mode)은 영문 · 숫자 · `_` · `-` 만 남기고 40자까지만 로그에 찍는다. mode 는 GitHub 식처럼 대소문자를 가리지 않는다. 읽지 못한 파일의 내용은 로그에 찍지 않는다.
  - 테스트 실행 명령은 그대로다 — 정기 · push · 수동 실행과 Teams 선택 카드의 실행은 전과 같이 돈다.

## 2026-12-21

### Changed
- **테스트 잡 이름 `test` → `regression-test`** — Actions 화면에서 웹 2개 · 모바일 4개 워크플로의 두 번째 잡이 같은 이름(`duplicate-check` → `regression-test`)으로 보이게 잡 ID를 바꿨다(사용자 요청). 동작은 같다. 잡 ID·이름을 참조하는 곳(다른 잡의 `needs` · `github.job` · Teams 카드 스크립트 · 브랜치 보호 필수 검사)이 없어 다른 설정은 바꾸지 않는다.
- **중복 확인 잡 이름 `busy` → `duplicate-check`** — Actions 화면에서 이름만 보고도 하는 일을 알 수 있게 잡·단계 ID와 참조(`needs` · 출력 `skip`)를 바꿨다(사용자 요청). 동작은 같다. Teams 흐름은 잡 ID를 쓰지 않아 설정을 바꾸지 않는다. 스크립트 명령 `teams_card.py busy`는 화면에 안 보여 그대로 둔다.

## 2026-12-18

### Added
- **Teams 결과 알림** — Teams 버튼 실행(`repository_dispatch`)은 항상, 정기 실행은 통과가 아닐 때만 결과 카드를 Teams 그룹 채팅으로 보낸다(통과·실패 개수, 실패한 테스트, 걸린 시간, 리포트·재실행 버튼).
  - 단계 3개 추가: 시작 시각 기록 · 환경 값 모으기 · Teams 결과 알림. 알림이 실패해도 잡 결과는 바뀌지 않는다.
  - `.github/scripts/teams_card.py`: `report_summary.py` 파서로 결과를 읽어 카드를 만든다(표준 라이브러리만).
  - 웹후크 주소는 시크릿 `TEAMS_RESULT_WEBHOOK_URL` 로만 받는다. 시크릿이 없으면 보내지 않는다.
- **같은 테스트 중복 요청 건너뛰기** — 앞 잡 `busy` 가 같은 워크플로의 Teams 실행이 아직 돌고 있는지 보고, 돌고 있으면 이번 요청은 테스트를 돌리지 않고 「이미 실행 중」 카드를 보낸다. 확인이 실패하면 막지 않는다.

## 2026-12-16

### Changed
- **CI 화면 리포트를 Allure 3 한 파일 리포트로 전환** — 아티팩트의 `allure-report/index.html` 을 더블클릭으로 연다(서버 불필요).
  - 디버깅: 실패한 시도마다 스크린샷 · 영상 · **trace** 가 리포트에 들어간다. trace 는 `Playwright Trace` 칸의 ↗ 버튼으로
    trace 뷰어(trace.playwright.dev)에서 바로 열린다(인터넷 필요). 전에는 `trace.zip` 을 내려받아 따로 열어야 했다.
  - 결과 확인: `--reruns` 재시도가 한 테스트로 묶이고, 재시도에서 통과한 테스트는 "재시도 시 변경됨"으로 표시된다.
    pytest-html 은 시도마다 행이 따로 나오고 상단 재시도 수도 실제(3회)와 다르게 7로 보였다(로컬 실측).
  - 첨부는 `conftest.py` 의 makereport 훅이 한다 — pytest-playwright 가 teardown 리포트 `user_properties` 에 남기는 산출물 목록을
    그대로 읽어 재시도 폴더(`-retry1` …)의 파일이 해당 시도에 붙는다. `ALLURE=true` 일 때만 동작한다.
  - CI: 테스트 단계에 `ALLURE=true`, Node 22 + `npx --yes allure@3.34.1 generate`(설정 `.github/allure/allurerc.mjs` — 한 파일 · 한국어),
    업로드에 `allure-report/` 추가, 결과 요약의 "열 파일" 안내를 `allure-report/index.html` 로(없으면 `reports/report.html`).
    pytest-html `report.html` 은 결과 요약 표의 입력이라 그대로 만든다.
  - 로컬: `make allure` 를 Allure 2 CLI(Java 필요)에서 `npx allure@3.34.1`(Node 22.18+)로 바꾸고, `make allure-open` 은 파일을 바로 연다.
  - 문서: `docs/allure-guide.md` 를 새로 쓰고 `docs/ci-guide.md` · `docs/setup-guide.md` · `README.md` 를 맞췄다.
- **ruff 검사에서 `.github/scripts/report_summary.py` 제외** — 4개 저장소가 공유하는 파일이라 원본과 같게 두려고 뺀다(줄 길이 5건).
- **코드 리뷰 반영**(내장 리뷰 + Fable 리뷰가 같은 3건을 지적)
  - 첨부 중 예외(디스크 부족 · 출력 인코딩 등)가 makereport 훅 밖으로 새면 INTERNALERROR 로 남은 테스트가 전부 멈췄다 →
    산출물마다 예외를 삼키고 `warnings summary` 에 경고로 남긴다(첨부를 일부러 실패시켜 남은 테스트가 계속 도는 것 확인).
  - Allure 생성 단계(setup-node · generate)에 `continue-on-error: true` — npm 장애 등으로 리포트를 못 만들어도
    테스트가 다 통과했으면 잡은 초록이다. 이때 요약의 열 파일 안내는 `reports/report.html` 로 바뀐다.
  - `pytest-playwright>=0.8` → `>=0.10` — 첨부가 0.10 에서 생긴 산출물 목록(user_properties)에 의존한다.
    0.10 이 Python 3.10 이상을 요구해 `requires-python` · ruff `target-version` 도 3.10 으로 올렸다(CI · Docker 는 3.12).
  - 워크플로에 `permissions: contents: read` — npx 로 받는 도구가 GITHUB_TOKEN 으로 저장소를 바꾸지 못하게 한다.

### 검증
- 로컬: 시험용 테스트(항상 실패 1 · 첫 시도만 실패 1, 검증 후 삭제)를 `ALLURE=true python -m pytest --reruns 2` 로 실행 →
  시도 3번에 각 시도의 스크린샷 · trace · 영상이 붙는 것 확인(파일 해시가 시도마다 다름). 워크플로의 생성 · 요약 단계 명령을 그대로 실행해
  리포트 5.6MB · 요약 "실패 1 · 재시도 후 통과 1" · 열 파일 `allure-report/index.html` 확인. 리포트에서 재시도 탭(2회)과
  trace 뷰어 열기(동작 목록 표시) 확인. `ALLURE` 없이 실행하면 `allure-results/` 가 생기지 않는 것 확인.
  `ruff check` · actionlint · YAML 파싱 통과.
- 원격: 작업 브랜치 `ci/allure3` 수동 실행 49758579198 ✅ 28/28 — 모든 단계 통과, 아티팩트 `allure-report/index.html` 2.0MB가
  열림(상단 총계 28 · 통과 28, 페이지 오류 0), 요약 단계가 열 파일로 Allure 리포트를 안내. `main` 빨리 감기(`9a8124c → 1b2f452`) 뒤
  push 실행 49758986884 ✅ (테스트 · Allure 생성 · 업로드 · 요약 모두 통과).

### Added
- **Teams 버튼으로 회귀 테스트 실행** — Teams 채팅방 카드의 버튼(Power Automate)이 보내는 `repository_dispatch` 이벤트 `teams-regression`을 받아 정기 실행과 같은 테스트를 돌린다. 런 제목은 `[Teams] Regression Test`.
  `repository_dispatch` 는 기본 브랜치(main)의 워크플로 파일만 동작한다. 요청자(Teams 사용자) 정보는 이벤트 페이로드에 넣지 않는다.

## 2026-12-15

### Added
- **CI 결과 요약(Job Summary)**: 실행 화면 Summary 탭에 전체 · 통과 · 실패 · 건너뜀 · **재시도 후 통과** 수와 실패 사유를 표로 남긴다.
  그동안 실행 화면에는 ✅ 표시만 있어, 숫자나 `--reruns` 뒤에 숨은 플레이키를 보려면 zip 을 받아 열어야 했다.
  재시도는 pytest-html 리포트의 테스트별 결과 목록(`['Rerun', 'Passed']`)에서 읽는다
  (JUnit XML 은 재시도를 같은 테스트 2줄로만 남겨 구분이 안 된다 — 로컬 실측). 요약이 실패해도 잡 결과는 바꾸지 않는다(`continue-on-error`).
  같은 스크립트(`.github/scripts/report_summary.py`)를 playwright-saucedemo · cypress-saucedemo · appium_saucelabs · maestro_sauceLabs 4곳에 똑같이 두었다 — 고치면 함께 고친다. 테스트 단계가 실패로 끝났는데 결과에 실패가 없으면(기기 연결이 끊겨 중간 종료 등) '중간에 멈췄어요' 경고를 띄우고, 업로드된 파일이 없으면 열라는 안내를 뺀다.

### 검증
- 로컬: 12-14 예약 실행 리포트(28/28 통과)와 재시도 · 건너뜀이 섞인 시험 리포트로 표 출력 확인. actionlint · YAML 파싱 통과.
- CI: 런 49495030144(작업 브랜치 `ci/report-summary`, 수동 실행) ✅ — 요약 단계가 Summary 탭에 기록(통과 28), 아티팩트의 `reports/report.html` 확인.

## 2026-11-04

### Fixed
- **상품 상세 테스트 플레이키 (데일리 레그레션 성공률 42%)**: 최근 30일 스케줄 런 26회 중 15회 실패. 실패는 모두 `test_product_detail.py` 에서 `ProductDetailPage 로드 확인` → `strict mode violation: get_by_test_id("inventory-item-name") resolved to 6 elements` 였다(재시도 2회까지 같은 실패).
  - **원인**: `ProductDetailPage.ready_locator()` 가 상품명(`inventory-item-name`)이었는데, 이 test id 는 **목록 화면의 상품명 6개와 같다**. 상품 클릭 직후 화면 전환 전에 판정하면 6개가 잡히고, Playwright 는 strict mode 위반을 기다리지 않고 즉시 실패시킨다. 목록 화면에서 직접 확인: 옛 기준은 **0.01초 만에** strict mode 위반으로 실패.
  - **수정**: 상세 화면에만 있는 `back-to-products` 버튼을 준비 판정 기준으로 변경. 목록 화면에서는 절대 잡히지 않아 전환이 끝날 때까지 자동 대기한다(목록 화면 판정 시 3초 대기 후 timeout — 오탐 없음). 다른 페이지 객체의 `ready_locator()` 6개는 코드상 모두 그 페이지에만 있는 요소(test id)라 같은 문제가 없다. 재발 방지를 위해 `BasePage.ready_locator()` docstring 에 "그 페이지에만 있는 요소여야 한다" 규칙을 명시했다.
  - 남은 약점(이번 범위 밖): 상세의 `name`/`desc`/`price` 로케이터는 목록과 test id 가 같아 `expect_loaded()` 없이 쓰면 같은 문제가 날 수 있다(상세 전용 컨테이너 test id 가 없어 범위 한정 불가). id 없는 상세(`ITEM NOT FOUND`)도 준비로 판정된다 — 이전 기준도 동일했다.
  - **검증(로컬, 재시도 없음)**: `test_product_detail.py` 5회 연속 3/3, 전체 28/28 통과, `ruff check` 통과.
- **데일리 레그레션 재활성화**: 저장소 무활동 60일로 GitHub 이 스케줄 워크플로를 자동 정지(`disabled_inactivity`, 마지막 런 2026-10-30)했다. 위 수정 후 워크플로를 다시 켰다.

## 2026-08-31

### Changed
- **할 일 섹션 이름 변경**: `[Unreleased]` → `Todo`. 이 저장소는 배포 버전을 찍지 않아 Keep a Changelog 의 `[Unreleased]`(완료됐으나 미배포) 의미와 실제 용도(미착수 할 일)가 어긋나 있었다. 처음 보는 사람이 바로 이해하도록 용도를 드러내는 이름으로 바꾸고, 상단 안내에 그 이유를 명시. 전역 세션 규칙이 `Todo` 를 인식하므로 "하이/바이" 브리핑은 그대로 동작한다.
- **CI 액션 버전 업**: `actions/checkout@v4`·`setup-python@v5`·`upload-artifact@v4` → 각 **v7**. Node.js 20 지원 종료로 매 실행마다 deprecated 경고가 출력됐다(GitHub 이 Node 24 로 강제 실행해 동작 자체는 정상이었으나, 이 호환 장치는 영구적이지 않다). 템플릿 저장소에 먼저 적용해 정상 동작(CI success, 경고 0건)을 확인한 뒤 반영. `[Unreleased]` 해당 항목 완료 처리.

### Added
- **README 에 CI 상태 배지 추가**: 저장소 Public 전환에 맞춰 기본 브랜치 최신 CI 상태를 첫 화면에 노출. 워크플로 **파일 경로 기반** URL(`.../actions/workflows/playwright.yml/badge.svg`)을 사용 — 이름 기반 레거시 URL은 워크플로 이름을 바꾸면 깨진다(이 프로젝트는 이미 두 번 변경). 스케줄 실행만 보는 링크도 함께 안내.

### Changed
- **저장소 공개 전환**: Private → **Public**. 전환 전 히스토리 전체(모든 커밋의 blob) 민감정보 스캔 수행 — 키/토큰 0건, 민감 파일명 0건(`.env.example` 만 존재), 회사·내부망 정보 0건, 이메일/개인경로 0건. 코드에 하드코딩된 자격증명은 saucedemo **공개 데모 계정**뿐이며 `GIT_RULES.md` §3 예외 대상이다.

## 2026-08-28

### Added
- **CI 런 제목(`run-name`) 지정**: Actions 목록에서 스케줄/수동 실행 런이 모두 워크플로 이름으로만 표시돼 구분되지 않던 문제를 해결. `schedule` → `야간 회귀`, `workflow_dispatch` → `수동 실행` 로 덮어쓰고, 그 외에는 **빈 문자열**을 넘겨 기본 동작(push=커밋 메시지, PR=PR 제목)을 유지한다(“run-name 이 생략되거나 공백뿐이면 이벤트별 기본 정보로 설정된다” — GitHub 워크플로 문법 문서).

### Changed
- **스케줄 런 표시 이름 변경**: `야간 회귀` → `[Daily] Regression Test`. `run-name` 값과 함께 워크플로 주석·`docs/ci-guide.md` 트리거 표의 명칭도 맞췄다. 대괄호는 GitHub 표현식의 문자열 리터럴 안에 있어 YAML/표현식 모두 안전(파싱 검증 완료).
- **문단 줄바꿈 정리**: 마크다운이 문단 내 단일 개행을 공백으로 렌더링해 여러 문장이 한 덩어리로 보이던 부분을, 문장이 끝나는 지점에 빈 줄을 넣어 분리. README 4곳 + `docs/` 6개 문서 12곳(총 16곳). 한 문장이 두 줄에 걸친 곳과 목록 항목의 이어짐 줄은 구조가 깨지므로 제외.

## 2026-08-27

### Changed
- **저장소 이름 변경**: `playwright_swagLabs_py` → `playwright-saucedemo`. 이에 맞춰 코드 내 참조를 갱신 — `docs/setup-guide.md` 클론 URL·`cd` 경로, `GIT_RULES.md` 원격 주소, `README.md` 구조 트리 루트, `pyproject.toml` 패키지명(`playwright-swaglabs` → `playwright-saucedemo`). 패키지명 변경에 따라 `pip install -e ".[dev]"` 재실행 및 구 `playwright-swaglabs` 등록 제거 필요(로컬 수행 완료). 테스트 대상 앱의 제품명인 **SwagLabs 표기는 그대로 유지** — 저장소 이름과 무관한 고유명사다.
- **CI 워크플로 표시 이름 변경**: `Playwright - SaucedLabs` → `playwright - saucedemo`.
- **야간 회귀 실행 시각 변경**: `cron '40 21 * * *'`(KST 06:40) → `'5 18 * * *'`(UTC 18:05 = KST 03:05). 스케줄은 정시 보장이 아니라 "이 시각 이후 여유될 때" 발동하는데, 2026-08-27 GitHub Actions Critical 장애로 **+203분 지연**되어 KST 10:02에 실행됐다(평소 +19분). 새벽으로 옮겨 출근 전까지 약 6시간 버퍼를 확보 — 3시간 지연돼도 06:30 이전 완료. `docs/ci-guide.md` 에 실측 지연 데이터와 UTC/KST 날짜 차이 주의 반영.
- **CI 워크플로 표시 이름 변경**: `Playwright Tests` → `Playwright - SaucedLabs`. Actions 탭 사이드바와 이후 런에 반영된다. 과거 런은 내부 기록(`run.name`)에 실행 시점 이름을 그대로 유지하지만, 스케줄 런의 목록 제목은 워크플로의 **현재** 이름으로 표시되므로 지난 야간 회귀도 새 이름으로 보인다(실측 확인).

## 2026-08-24

### Fixed
- **CI 워크플로우 YAML 문법 오류 수정**: `playwright.yml` 31행 step 이름의 `(CI: 실패 시 2회 재시도)` 안에 있는 콜론+공백을 YAML 파서가 "키: 값" 구분자로 오인해, 2026-07-02 최초 푸시부터 모든 CI 런이 job 생성 없이 0초 startup failure 였다. 이름 전체를 따옴표로 감싸 해결(`Invalid workflow file ...#L31` 어노테이션 근거). 재발 방지로 `GIT_RULES.md` §10 커밋 전 검증에 워크플로우 YAML 파싱 명령 추가, 이를 위해 `pyyaml` 을 dev 의존성에 추가.

### Added
- **CI 야간 회귀(schedule) 트리거 추가**: 매일 `cron: '40 21 * * *'`(UTC 21:40 = KST 06:40) 자동 실행. 코드 변경이 없어도 돌기 때문에 대상 사이트(saucedemo) UI·셀렉터 변화와 플레이키 테스트를 감지한다. 정시 대신 40분으로 둔 이유는 GitHub 정시 부하로 인한 지연 회피. `docs/ci-guide.md` 에 트리거 4종(push/PR/수동/스케줄) 표와 `gh workflow run`·`gh run rerun` 사용법, 스케줄 제약(UTC 기준·기본 브랜치 한정·60일 무활동 시 자동 비활성화) 정리.
- **README 서두에 테스트 대상 사이트 소개 추가**: SwagLabs(saucedemo.com)가 무엇인지(Sauce Labs 공개 데모 쇼핑몰, 핵심 플로우, 동작이 다른 데모 계정들) 프로젝트 소개 앞에 명시.

### Changed
- **환경 세팅 가이드 통합**: README 빠른 시작 + `docs/environment-guide.md` + `.env.example` 사용법에 흩어져 있던 세팅 설명을 `docs/setup-guide.md` 하나로 통합(`git mv`로 이력 보존). 사전 요구사항·설치 5단계·설치 검증·Docker 대체 경로 추가, 기존 환경/시크릿 관리 내용은 §5~§7로 편입. README 빠른 시작은 요약본으로 유지하고 통합 가이드 포인터 추가, 문서 인덱스 갱신.
- **변경 이력 문서 개편**: `change_notes.md` + `Todo.md` → `CHANGELOG.md`(Keep a Changelog 형식) 단일 파일 통합. 미완료 할 일은 `[Unreleased]`로 큐레이션 — 이미 완료된 "git 초기화 & 원격 푸시" 항목은 제외. 구 `Todo.md` 원본은 하단 부록 A에 무손실 보존.

## 2026-07-02

### 프로젝트 신규 생성 — playwright_swagLabs_py
- `playwright_template_py`(템플릿) 구조/컨벤션을 계승하고, `cypress_swagLabs`의 SwagLabs(saucedemo) 시나리오 전체를 Playwright + pytest(Python)로 이식.
- **실제 브라우저 라이브 분석**: Playwright로 saucedemo.com 전 플로우(로그인→인벤토리→상세→카트→체크아웃 3단계→완료)를 주행하여 모든 `data-test` 셀렉터·상품 6종·정렬옵션·에러 텍스트·금액 계산을 실측 검증 후 코드 작성.
- **POM 구성**(1급 승격):
  - `src/pages/`: base_page, login, inventory, product_detail, cart, checkout_info, checkout_overview, checkout_complete
  - `src/components/`: header_component (버거메뉴/로그아웃/리셋/카트배지)
  - `src/data/test_data.py`: 고객정보/계정/상품/에러 상수
- **테스트 28종**: login(5) / inventory(7) / cart(4) / checkout(5) / menu(2) / product_detail(3) / purchase(1) / smoke(1)
- **인프라**: pyproject(ruff/pytest/markers), 루트 conftest(ko-KR·Asia/Seoul·콘솔캡처·Allure), tests/conftest(data-test testId·storage_state 로그인 1회·페이지 fixture), Dockerfile/docker-compose, GitHub Actions, docs/, .env.example.
- **검증**: `.venv` 생성 → `pip install -e '.[dev]'` → `ruff` 통과 → 실제 saucedemo 대상 **pytest 28 passed, 0 failed (22s)**.

### 규칙 준수
- 주석/docstring 한국어, 식별자 영어. 고정대기 금지(로케이터 자동대기 + `expect` 폴링, 가격정렬은 `wait_for_function`). 에러 검증은 접두사 고려해 `to_contain_text` 부분매칭. 비밀번호 로깅 금지.

---

## 부록 A — 구 `Todo.md` 원본 (2026-08-24 통합 시점, 무손실 보존)

# 할 일 (Todo)

## 진행 중
- (없음)

## 완료
- [x] 템플릿 클론/분석 + cypress 시나리오 분석
- [x] 실제 saucedemo 브라우저 라이브 분석
- [x] POM 페이지/컴포넌트 8종 작성
- [x] 테스트 28종 작성 + 실제 실행 통과(28 passed)

## 다음 추천 작업 (우선순위순)
1. **git 초기화 & 원격 푸시**: `git init` → github.com/sphh12/playwright_swagLabs_py 레포 생성/연결 → 최초 커밋/푸시 (GIT_RULES.md 참고).
2. **CI 시크릿/브라우저 매트릭스**: GitHub Actions에 chromium 외 firefox/webkit 매트릭스 확장, 필요 시 계정 시크릿 주입.
3. **Allure 리포트 파이프라인**: `ALLURE=true`로 실행 후 `allure serve`/CI 아티팩트 연동 확인.
4. **추가 시나리오**: problem_user / performance_glitch_user 계정 케이스, 상세 페이지 상품별(6종) 파라미터라이즈, 결제 실패/경계값 확장.
5. **병렬 실행 튜닝**: `pytest -n auto`(xdist) 동작/세션 storage_state 상호작용 점검.
