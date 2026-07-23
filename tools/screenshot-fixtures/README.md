# 스크린샷용 더미 데이터

`docs/images/`의 대시보드·강사 코칭 스크린샷 2장은 실제 강의 데이터 대신, 이 폴더의 스크립트로
생성한 **합성 더미 데이터**로 캡처했다. 실제 서비스 파이프라인(`src/`, `service/`)에는 포함되지
않는 포트폴리오 전용 도구다.

## 사용법

```bash
# 저장소 루트에서
python tools/screenshot-fixtures/generate_dummy_report.py
```

`reports/demo-cloud-basics/`에 가상 강사·가상 강의 세션 3회(18항목 x 3세션) 데이터를 생성한다.
이후 로컬로 앱을 띄워(`LECTURE_DEV_USER=demo@test.com streamlit run service/app.py`) 해당
보고서를 열어 화면을 캡처했다.
