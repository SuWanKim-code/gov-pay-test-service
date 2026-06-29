"""
GovPay-Zip FastAPI 백엔드 (Vercel serverless)
- Streamlit에서 완전히 분리
- GET /api/match (query param) / POST /api/match (JSON body)
- GET /share/:token → 디코딩 + 매칭 → 결과 반환
"""
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
import os, sys, math

# ── 엔진 import (app/engine/matcher.py) ──────────────────────────────────────
# Vercel 서버리스는 /api/가 루트 → 프로젝트 루트는 한 단계 위
PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_ROOT)

from app.engine.matcher import (
    Profile, normalize_region, normalize_household, normalize_job,
    run_matching_engine, _enrich_results,
    REGION_MAP, HOUSEHOLD_MAP, JOB_MAP,
)
from app.utils.url_helper import decode_profile as decode_url_hash


def calc_age(birth_year: int) -> int:
    today = date.today()
    return today.year - birth_year


# ── FastAPI 앱 ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="GovPay-Zip API",
    description="정부 지원금 매칭 엔진 API",
    version="0.1-mvp",
    docs_url="/api/docs",
    redoc_url=None,
)

# CORS — 프론트엔드 도메인 허용
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Vercel preview 도메인도 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 스키마 ──────────────────────────────────────────────────────────────────

class MatchRequest(BaseModel):
    """프로필 매칭 요청"""
    age: int | None = Field(None, ge=0, le=120, description="만 나이 (birth_year 제공 시 자동 계산)")
    birth_year: int | None = Field(None, ge=1920, le=2025, description="생년 (age 자동 계산용)")
    region_raw: str = Field(..., description="거주 지역 (정규화 전 원본)")
    household_raw: str = Field(..., description="가구형태 (정규화 전 원본)")
    job_raw: str = Field(..., description="직업 (정규화 전 원본)")
    income: Optional[float] = Field(None, ge=0, description="월 소득 (만원)")


class BenefitResponse(BaseModel):
    """단일 혜택 응답"""
    id: str
    name: str
    agency: str
    amount: str
    support_type: str = ""
    income_criteria: str = ""
    deadline: str = ""
    deadline_note: str = ""
    is_urgent: bool = False
    is_expired: bool = False
    apply_url: str = ""
    contact: str = ""
    keywords: list = []
    source: str = ""


class MatchResponse(BaseModel):
    """매칭 결과 응답"""
    count: int
    profile: dict
    benefits: list[BenefitResponse]


class ShareTokenResponse(BaseModel):
    """공유 토큰 디코딩 결과"""
    age: int
    region: str
    household: str
    job: str
    income: Optional[float] = None


# ── 매칭 엔드포인트 ─────────────────────────────────────────────────────────

@app.post("/api/match", response_model=MatchResponse)
def post_match(body: MatchRequest):
    """
    POST /api/match
    JSON body로 프로필 전송 → 혜택 매칭.
    """
    age = body.birth_year
    if age is None:
        age = body.age
    else:
        age = calc_age(age) if age > 1900 else body.age

    profile = Profile(
        age=age,
        region=normalize_region(body.region_raw),
        household=normalize_household(body.household_raw),
        income=body.income,
        job=normalize_job(body.job_raw),
    )

    raw_results = run_matching_engine(profile)
    results = _enrich_results(raw_results)

    benefits_out = []
    for b in results:
        benefits_out.append(BenefitResponse(
            id=b.id, name=b.name, agency=b.agency, amount=b.amount,
            support_type=b.support_type or "",
            income_criteria=b.income_criteria or "",
            deadline=b.deadline, deadline_note=b.deadline_note or "",
            is_urgent=b.is_urgent, is_expired=b.is_expired,
            apply_url=b.apply_url or "",
            contact=b.contact or "",
            keywords=list(b.keywords) if b.keywords else [],
            source=b.source or "",
        ))

    return MatchResponse(
        count=len(results),
        profile={
            "age": profile.age, "region": profile.region,
            "household": profile.household, "job": profile.job,
            "income": profile.income,
        },
        benefits=benefits_out,
    )


# GET 버전 (query param — 브라우저/셸 테스트용)
@app.get("/api/match", response_model=MatchResponse)
def get_match(
    age: int = Query(..., ge=0, le=120),
    region: str = Query(..., description="거주 지역"),
    household: str = Query(..., description="가구형태"),
    job: str = Query(..., description="직업"),
    income: Optional[float] = Query(None, ge=0, description="월 소득 (만원)"),
    birth_year: Optional[int] = Query(None, ge=1920, le=2025, description="생년 (age 대신)"),
):
    age = birth_year if birth_year else age
    profile = Profile(
        age=age,
        region=normalize_region(region),
        household=normalize_household(household),
        income=income,
        job=normalize_job(job),
    )

    raw_results = run_matching_engine(profile)
    results = _enrich_results(raw_results)

    benefits_out = []
    for b in results:
        benefits_out.append(BenefitResponse(
            id=b.id, name=b.name, agency=b.agency, amount=b.amount,
            support_type=b.support_type or "",
            income_criteria=b.income_criteria or "",
            deadline=b.deadline, deadline_note=b.deadline_note or "",
            is_urgent=b.is_urgent, is_expired=b.is_expired,
            apply_url=b.apply_url or "",
            contact=b.contact or "",
            keywords=list(b.keywords) if b.keywords else [],
            source=b.source or "",
        ))

    return MatchResponse(
        count=len(results),
        profile={
            "age": profile.age, "region": profile.region,
            "household": profile.household, "job": profile.job,
            "income": profile.income,
        },
        benefits=benefits_out,
    )


# ── 공유 뷰어 ────────────────────────────────────────────────────────────────

@app.get("/api/share/{token}")
def api_share_view(token: str):
    """
    GET /api/share/{token}
    URL 해시 디코딩 → 프로필 복원 → 매칭 결과 JSON 반환.
    뷰어 프론트에서 렌더용.
    """
    profile_data = decode_url_hash(token)
    if profile_data is None:
        raise HTTPException(status_code=400, detail="잘못된 공유 토큰")

    age = profile_data.get("age")
    if age is None:
        raise HTTPException(status_code=400, detail="프로필 데이터 누락")

    try:
        age = int(age)
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="나이 형식 오류")

    prof = Profile(
        age=age,
        region=normalize_region(profile_data.get("region", "전국")),
        household=normalize_household(profile_data.get("household", "1인가구")),
        income=float(profile_data["income"]) if profile_data.get("income") else None,
        job=normalize_job(profile_data.get("job", "무직")),
    )

    raw_results = run_matching_engine(prof)
    results = _enrich_results(raw_results)

    benefits_out = []
    for b in results:
        benefits_out.append(BenefitResponse(
            id=b.id, name=b.name, agency=b.agency, amount=b.amount,
            support_type=b.support_type or "",
            income_criteria=b.income_criteria or "",
            deadline=b.deadline, deadline_note=b.deadline_note or "",
            is_urgent=b.is_urgent, is_expired=b.is_expired,
            apply_url=b.apply_url or "",
            contact=b.contact or "",
            keywords=list(b.keywords) if b.keywords else [],
            source=b.source or "",
        ))

    return MatchResponse(
        count=len(results),
        profile={
            "age": prof.age, "region": prof.region,
            "household": prof.household, "job": prof.job,
            "income": prof.income,
        },
        benefits=benefits_out,
    )


# ── 정적 파일 서빙 (Vercel 정적 호스팅과 충돌 주의) ──────────────────────

# Vercel 배포에서는 이 경로가 정적 파일에 의해 오버라이드됨.
# 로컬 개발용:
#   python -m uvicorn api.main:app --reload --port 8000
#   → /static/ 아래 파일 서빙

STATIC_DIR = os.path.join(PROJ_ROOT, "static")
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ── 헬스 체크 ────────────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    return {"status": "ok", "engine": "active", "benefits_count": len(run_matching_engine(Profile(age=34, region="서울", household="1인가구", job="프리랜서")))}
