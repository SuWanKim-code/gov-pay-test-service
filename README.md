# GovPay-Zip: 정책자금 알리미
> "내 상황 입력하면 30초 안에 받을 수 있는 정부 지원금 전체가 뜬다"
> MVP public web service powered by Streamlit + 공공데이터 (보조금24 / 복지를)

## Features
- 10초 프로필 입력 (나이/지역/가구/소득/직업)
- 실시간 혜택 매칭 — 금액·마감·신청링크 포함
- 마감 임박 뱃지 (D-30 이하 빨간색)
- 공유 링크 — 프로필 해시로 타 사용자에게 혜택 공유
- cc0 공공데이터 출처 표기

## Dev
```bash
pip install -r requirements.txt
streamlit run app/main.py
```

## Deploy
- [Render](govpayzip.onrender.com) (free tier)
- GitHub Actions CI (test → deploy on push to main)

## Data Source
- 행정안전부 공공서비스 정보(보조금24) — CC0
- 한국사회보장정보원 중앙부처복지서비스 — CC0
- 내장 `data/benefits.json` (keyword/tag 매칭엔진 기반)

## Privacy
- 프로필은 세션에서만 유지. 서버에 저장되지 않음
- 공유 링크는 공개된 혜택 데이터만 전송
- 개인정보처리방침: /privacy
