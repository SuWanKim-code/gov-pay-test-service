"""
Utility: URL 해시 인코딩/디코딩 (프로필 공유용)
- Profile JSON → Base64URL 해시 → /share/<token>
- 서버 저장 없음. 토큰 디코딩만으로 완전 복원.
"""
import base64, json
from typing import Any


def encode_profile(data: dict[str, Any]) -> str:
    """
    프로필 dict → Base64URL 해시 (공백 제거)
    예: {'age':34,'region':'서울'} → "eyJhZ2UiOjM0LCJyZWdpb24iOiJTYb3VsLIn0"
    """
    json_str = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    b64 = base64.urlsafe_b64encode(json_str.encode('utf-8')).decode('ascii')
    # 패딩 '=' 제거 (URL 안전 + 길이 단축)
    return b64.rstrip('=')


def decode_profile(hash_str: str) -> dict[str, Any] | None:
    """
    공유 URL 해시 → 프로필 dict.
    실패 시 None 반환.
    """
    try:
        # Base64URL 패딩 복원
        padded = hash_str + '=' * (-len(hash_str) % 4)
        json_bytes = base64.urlsafe_b64decode(padded)
        return json.loads(json_bytes)
    except Exception as e:
        return None
