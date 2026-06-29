"""
Tests for URL helper.
"""
import pytest
from app.utils.url_helper import encode_profile, decode_profile


def test_encode_decode_roundtrip():
    """인코딩/디코딩이 원본과 일치해야 함."""
    data = {
        "age": 34,
        "region": "서울",
        "household": "1인가구",
        "job": "프리랜서",
        "income": 280.0,
    }
    token = encode_profile(data)
    # 공백 제거 + 패딩 제거된 Base64URL이어야 함
    assert isinstance(token, str)
    assert len(token) > 0
    decoded = decode_profile(token)
    assert decoded == data


def test_decode_invalid():
    """잘못된 해시 디코딩 시 None 반환."""
    assert decode_profile("!!!invalid!!!") is None
    assert decode_profile("") is None


def test_encode_empty():
    """빈 dict 인코딩."""
    token = encode_profile({})
    decoded = decode_profile(token)
    assert decoded == {}
