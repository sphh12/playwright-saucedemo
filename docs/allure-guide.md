# Allure 리포트 가이드

CI 는 **Allure 3 한 파일 리포트**(`allure-report/index.html`)를 기본 화면 리포트로 만든다(2026-12-16~).
pytest-html `report.html` 도 계속 만든다 — 실행 화면의 결과 요약 표(Job Summary)가 이 파일을 읽는다.

| 리포트 | 용도 |
| ------ | ---- |
| `allure-report/index.html` | 결과 확인 · 실패 디버깅 (재시도 묶음, 스크린샷·영상·trace 첨부) |
| `reports/report.html` | 결과 요약 표의 입력, 가벼운 목록 확인 |
| `test-results/<테스트>/trace.zip` | trace 를 로컬에서 직접 열 때 (`playwright show-trace`) |

## CI 리포트 보는 법

Actions 실행 → Artifacts → `playwright-report` 다운로드 → 압축 해제 → `allure-report/index.html` 더블클릭.
서버 없이 열린다(한 파일에 데이터가 모두 들어 있다).

실패한 테스트를 열면:

- **개요** 탭 — 오류 메시지와 Playwright call log, `Playwright Trace` 칸
- **재시도** 탭 — `--reruns` 로 다시 돈 시도. 재시도에서 통과하면 목록에 재시도 아이콘과 "재시도 시 변경됨"이 표시된다(플레이키)
- **첨부파일** 탭 — 시도별 `실패 스크린샷` · `실패 영상` · `Playwright trace`

`Playwright Trace` 칸의 **↗ 버튼**을 누르면 trace 뷰어(trace.playwright.dev)가 새 탭으로 열리고 trace 가 바로 실린다.
동작마다 전후 화면 · 네트워크 · 콘솔을 볼 수 있다. 뷰어 페이지를 받아야 하므로 **인터넷이 필요**하다.
오프라인이면 같은 아티팩트의 `test-results/<테스트>/trace.zip` 을 `playwright show-trace <경로>` 로 연다.

## 로컬에서 쓰기

1. `.env` 에 아래 한 줄을 추가한다 (셸 명령이 아니라 `.env` 파일 내용이다):

   ```
   ALLURE=true
   ```

2. 테스트 실행 후 리포트를 만들고 연다:

   ```bash
   pytest                 # allure-results/ 생성 (ALLURE=true 일 때만)
   make allure            # Allure 3 한 파일 리포트 생성 → allure-report/index.html
   make allure-open       # 브라우저로 열기
   ```

- `allure-pytest` 는 의존성에 포함되어 있어 파이썬 쪽 설치는 필요 없다.
- 리포트 생성은 `npx --yes allure@3.34.1` 로 한다 — **Node.js 22.18 이상**만 있으면 되고 Java·Allure CLI 설치가 필요 없다.
  버전은 CI 와 같게 고정했다. 설정 파일은 `.github/allure/allurerc.mjs` (한 파일 · 한국어 화면).
- `allure-results/` 는 실행마다 쌓인다. 이전 결과를 섞지 않으려면 실행 전에 지운다(`rm -rf allure-results`).

## 동작 방식

`conftest.py` 의 `pytest_configure` 가 `ALLURE=true` 일 때만 `--alluredir=allure-results` 를 활성화한다:

```python
def pytest_configure(config):
    if os.environ.get("ALLURE") == "true" and config.pluginmanager.hasplugin("allure_pytest"):
        if not getattr(config.option, "allure_report_dir", None):
            config.option.allure_report_dir = "allure-results"
```

실패한 시도의 산출물 첨부는 `conftest.py` 의 `pytest_runtest_makereport` 훅이 한다.
pytest-playwright(0.10+)가 teardown 리포트의 `user_properties` 에 남기는 산출물 목록
(`playwright_screenshot` · `playwright_video` · `playwright_trace`)을 그대로 읽으므로, 재시도마다 다른 폴더(`-retry1` …)의
산출물이 해당 시도에 정확히 붙는다. trace 는 MIME `application/vnd.allure.playwright-trace` 로 붙여야 Allure 3 가 trace 뷰어 버튼을 보여 준다.

실패한 테스트의 콘솔 로그는 `capture_console` fixture 가 Allure 첨부로도 남긴다.

## 알아 둘 점

- 크기 — 모두 통과한 날은 약 1.5MB(Allure 화면 자체). 실패 1건이 재시도 2회까지 돌면 스크린샷·영상·trace 가 3벌 들어가 5MB 안팎이 된다(2026-12-16 로컬 실측 5.6MB).
- 단계(step) 목록은 비어 있다 — allure-pytest 는 Playwright 동작을 단계로 기록하지 않는다. 동작 순서는 trace 에서 본다.
  단계가 필요하면 페이지 객체 메서드에 `@allure.step("...")` 을 단다.
- 개요 탭 아래쪽 `설정` 에 fixture 준비 단계(약 27개)가 나온다. 접혀 있으니 무시해도 된다.
- Allure 3 화면은 리포트 종류·버전 같은 사용 통계를 구글 분석으로 보낸다(테스트 내용은 보내지 않음). 3.34.1 에는 끄는 옵션이 없다.
