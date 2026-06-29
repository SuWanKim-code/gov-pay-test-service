"""
Tests for matching engine.
"""
import pytest
from app.engine.matcher import (
    run_matching_engine,
    compute_score,
    _make_profile,
    find_benefits_age34_seoul1p_freelance,
)


def test_matcher_age34_seoul1p_freelance():
    """34세·서울·1인가구·프리랜서 기준 시뮬레이션."""
    results = find_benefits_age34_seoul1p_freelance()
    assert len(results) >= 10, f"예상보다 적은 혜택: {len(results)}건"

    names = [b.name for b in results]
    assert "청년 월세 지원" in names, "청년월세 지원 누락"
    assert "국민취업지원제도 I 유형" in names, "국민취업지원제도 누락"
    assert "서울 청년 교통비 지원" in names, "서울 청교통비 누락"
    assert "1인가구 건강보험료 경감" in names, "건강보험료 경감 누락"


def test_matcher_age72_kyeonggi_elderly():
    """72세·경기·노인부부·연금수급자 기준 시뮬레이션."""
    results = run_matching_engine(_make_profile(72, "경기", "노인부부", "연금수급자"))
    assert len(results) >= 3, f"예상보다 적은 혜택: {len(results)}건"
    names = [b.name for b in results]
    assert any("기초연금" in n for n in names), "기초연금 누락"
    assert any("노인" in n for n in names), "노인 혜택 누락"


def test_normalization():
    """region/job/household normalization."""
    from app.engine.matcher import normalize_region, normalize_job, normalize_household
    assert normalize_region("서울") == "서울"
    assert normalize_region("seoul") == "서울"
    assert normalize_job("프리랜서") == "프리랜서"
    assert normalize_job("freelancer") == "프리랜서"
    assert normalize_household("1인가구") == "1인가구"
    assert normalize_household("혼자") == "1인가구"
