"""
GovPay-Zip 매칭 엔진 래퍼
- find_benefits.py의 로직을 Streamlit 친화적 순수 함수로 랩퍼
- st.cache_data 사용 안 함 (테스트 독립성 유지)
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional
import re as _re, os

BENEFITS_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "benefits.json")

# ─── 내장 복지서비스 데이터베이스 ───────────────────────────────────────────
BENEFITS_DATA = [
    # ── 청년/프리랜서 ──
    {"id": "r001", "name": "청년 월세 지원", "agency": "서울주택도시공사", "amount": "월 20만원 × 최대 12개월", "supportType": "현금지원", "ageMin": 19, "ageMax": 39, "regions": ["서울"], "households": ["1인가구", "부부+자녀", "한부모"], "jobs": ["직장인", "프리랜서", "구직자", "특수고용"], "incomeCriteria": "기준중위소득 60% 이하", "deadline": "2026-12-31", "deadlineType": "yearly", "applyUrl": "https://apply.lh.or.kr/", "contact": "1600-0000", "keywords": ["청년", "월세", "주거지원", "1인가구"], "source": "보조금24"},
    {"id": "r002", "name": "국민취업지원제도 I 유형", "agency": "고용노동부", "amount": "월 50만원 × 6개월 + 구직활동비", "supportType": "현금지원", "ageMin": 15, "ageMax": 69, "regions": ["전국"], "households": ["1인가구", "부부+자녀", "한부모", "다문화", "노인부부"], "jobs": ["구직자", "프리랜서", "특수고용", "직장인"], "incomeCriteria": "가구소득 중위소득 60% 이하, 재산 4억 이하(18~34세 청년은 재산 5억 이하)", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.work.go.kr/kua/", "contact": "1350", "keywords": ["취업", "구직", "청년", "생계비"], "source": "보조금24"},
    {"id": "r003", "name": "서울 청년 교통비 지원", "agency": "서울시", "amount": "연 10만원 한도", "supportType": "바우처", "ageMin": 19, "ageMax": 39, "regions": ["서울"], "households": ["1인가구", "부부+자녀"], "jobs": ["직장인", "프리랜서", "구직자", "학생"], "incomeCriteria": "소득 무관", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://traffic.seoul.go.kr/", "contact": "120", "keywords": ["청년", "교통비", "서울"], "source": "보조금24"},
    {"id": "r004", "name": "1인가구 건강보험료 경감", "agency": "국민건강보험공단", "amount": "보험료 최대 30% 경감", "supportType": "요금경감", "ageMin": 0, "ageMax": 99, "regions": ["전국"], "households": ["1인가구"], "jobs": ["직장인", "프리랜서", "특수고용", "구직자", "전업주부", "연금수급자"], "incomeCriteria": "연 소득 3,360만원 이하 1인가구", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.nhis.or.kr/", "contact": "1577-1000", "keywords": ["1인가구", "건강보험료", "경감", "의료비"], "source": "보조금24"},
    {"id": "r005", "name": "프리랜서 4대보험 가입 지원", "agency": "고용노동부", "amount": "고용보험료 일부 지원", "supportType": "현금지원", "ageMin": 19, "ageMax": 64, "regions": ["전국"], "households": ["1인가구", "부부+자녀"], "jobs": ["프리랜서", "특수고용"], "incomeCriteria": "고용보험 미가입 특수고용·프리랜서", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.ei.go.kr/", "contact": "1350", "keywords": ["프리랜서", "4대보험", "고용보험", "특수고용"], "source": "보조금24"},
    # ── 노인/연금수급자 ──
    {"id": "n001", "name": "기초연금", "agency": "국민연금공단", "amount": "월 최대 334,810원 (부부 감액 적용 시 월 최대 535,680원)", "supportType": "현금지원", "ageMin": 65, "ageMax": 99, "regions": ["전국"], "households": ["노인부부", "1인가구", "부부+자녀", "한부모"], "jobs": ["연금수급자", "무직"], "incomeCriteria": "소득인정액 기준중위소득 50% 이하", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.nps.or.kr/", "contact": "1355", "keywords": ["기초연금", "노인", "65세", "연금"], "source": "보조금24"},
    {"id": "n002", "name": "노인맞춤돌봄서비스", "agency": "보건복지부", "amount": "방문·전화 돌봄, 무엇이 필요한지 평가에 따라 제공", "supportType": "서비스지원", "ageMin": 65, "ageMax": 99, "regions": ["전국"], "households": ["노인부부", "1인가구", "한부모"], "jobs": ["연금수급자", "무직"], "incomeCriteria": "일상생활 독립이 어려운 저소득 고령자", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["노인", "돌봄", "65세", "복지로"], "source": "보조금24"},
    {"id": "n003", "name": "노인일자리 사업", "agency": "보건복지부", "amount": "월 27~57만원 (유형/근무시간에 따름)", "supportType": "현금지원", "ageMin": 65, "ageMax": 85, "regions": ["전국"], "households": ["노인부부", "1인가구"], "jobs": ["연금수급자"], "incomeCriteria": "만 65세 이상, 소득 기준 있음", "deadline": "매년 12월", "deadlineType": "yearly", "applyUrl": "https://www.seniorkorea.or.kr/", "contact": "02-747-0000", "keywords": ["노인", "일자리", "65세", "사회활동"], "source": "보조금24"},
    # ── 출산/육아 ──
    {"id": "c001", "name": "첫만남이용권", "agency": "보건복지부·지자체", "amount": "출생아 1인당 200만원 바우처", "supportType": "바우처", "ageMin": 0, "ageMax": 0, "regions": ["전국"], "households": ["부부+자녀", "한부모", "다문화"], "jobs": ["직장인", "프리랜서", "특수고용", "무직", "전업주부", "구직자", "연금수급자"], "incomeCriteria": "소득 무관 (출생아 기준)", "deadline": "출생일로부터 1년 이내", "deadlineType": "once", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["출산", "첫만남", "출생", "바우처", "육아"], "source": "보조금24"},
    {"id": "c002", "name": "부모급여", "agency": "보건복지부", "amount": "0세 월 100만원, 1세 월 50만원", "supportType": "현금지원", "ageMin": 0, "ageMax": 1, "regions": ["전국"], "households": ["부부+자녀", "한부모", "다문화"], "jobs": ["직장인", "프리랜서", "특수고용", "무직", "전업주부"], "incomeCriteria": "소득 무관", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["부모급여", "영아", "출산", "육아", "0세", "1세"], "source": "보조금24"},
    {"id": "c003", "name": "자녀장려금", "agency": "국세청", "amount": "가구당 최대 70만원", "supportType": "현금지원", "ageMin": 19, "ageMax": 99, "regions": ["전국"], "households": ["부부+자녀", "한부모", "다문화"], "jobs": ["직장인", "프리랜서"], "incomeCriteria": "부부합산 연간 총소득 4,000만원 미만, 재산 2.4억 미만", "deadline": "매년 5월", "deadlineType": "yearly", "applyUrl": "https://www.hometax.go.kr/", "contact": "126", "keywords": ["자녀장려금", "자녀", "장려금", "국세청", "출산"], "source": "보조금24"},
    {"id": "c004", "name": "아이돌봄서비스", "agency": "여성가족부", "amount": "소득 기준에 따라 요금 차등 (최대 90% 정부 지원)", "supportType": "서비스지원", "ageMin": 3, "ageMax": 12, "regions": ["전국"], "households": ["부부+자녀", "한부모"], "jobs": ["직장인", "프리랜서", "특수고용"], "incomeCriteria": "소득 기준 따라 지원율 차등 (가~라형)", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://dollbom.go.kr/", "contact": "1577-2514", "keywords": ["아이돌봄", "육아", "돌봄서비스", "자녀"], "source": "보조금24"},
    # ── 주거 ──
    {"id": "j001", "name": "청년월세 한시 특별지원", "agency": "국토교통부", "amount": "월 20만원 × 최대 12개월", "supportType": "현금지원", "ageMin": 19, "ageMax": 34, "regions": ["전국"], "households": ["1인가구", "부부+자녀", "한부모"], "jobs": ["직장인", "프리랜서", "구직자", "학생", "특수고용"], "incomeCriteria": "소득인정액 기준중위소득 60% 이하 + 재산 1.22억원 이하", "deadline": "2026-12-31", "deadlineType": "yearly", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["청년", "월세", "주거", "1인가구", "국토부"], "source": "보조금24"},
    {"id": "j002", "name": "전세자금대출 (주택도시기금)", "agency": "한국주택금융공사", "amount": "최대 2.5억원 금리 1.5~2.0%", "supportType": "대출지원", "ageMin": 19, "ageMax": 45, "regions": ["전국"], "households": ["1인가구", "부부+자녀"], "jobs": ["직장인", "프리랜서", "특수고용", "구직자"], "incomeCriteria": "연 소득 5,000만원 이하 (생애최초, 신혼부부 등 조건 다름)", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.hf.go.kr/", "contact": "1688-8114", "keywords": ["전세", "대출", "주택", "청년"], "source": "보조금24"},
    # ── 의료 ──
    {"id": "m001", "name": "본인부담상한제 (의료비 과다 부담 시 환급)", "agency": "국민건강보험공단", "amount": "연간 본인부담금 초과분 전액 환급 (소득 구간별 상한액 다름)", "supportType": "환급", "ageMin": 0, "ageMax": 99, "regions": ["전국"], "households": ["1인가구", "부부+자녀", "한부모", "다문화", "노인부부"], "jobs": ["직장인", "프리랜서", "연금수급자", "무직"], "incomeCriteria": "소득 구간별 연간 본인부담 상한액 초과자 (2026년 기준 1분위 93만원 ~ 10분위 598만원)", "deadline": "매년 8월", "deadlineType": "yearly", "applyUrl": "https://www.nhis.or.kr/", "contact": "1577-1000", "keywords": ["의료", "의료비", "환급액", "건강보험", "본인부담"], "source": "보조금24"},
    {"id": "m002", "name": "희귀난치성 질환자 의료비 지원", "agency": "질병관리청", "amount": "의료비·간병비 일부 지원", "supportType": "현금지원", "ageMin": 0, "ageMax": 99, "regions": ["전국"], "households": ["1인가구", "부부+자녀", "한부모", "다문화", "노인부부"], "jobs": ["직장인", "프리랜서", "연금수급자", "무직", "전업주부"], "incomeCriteria": "소득·재산 기준 충족 시", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["의료", "희귀난치", "희귀질환", "의료비"], "source": "보조금24"},
    # ── 소상공인/창업 ──
    {"id": "s001", "name": "소상공인 버팀목자금", "agency": "중소벤처기업부", "amount": "최대 300만원 (업종·피해 정도 따라 차등)", "supportType": "현금지원", "ageMin": 19, "ageMax": 99, "regions": ["전국"], "households": ["부부+자녀", "1인가구", "한부모"], "jobs": ["소상공인"], "incomeCriteria": "연 매출 3억원 이하 소상공인", "deadline": "2026년 연중 상시 접수", "deadlineType": "yearly", "applyUrl": "https://www.sbiz.or.kr/", "contact": "1357-1000", "keywords": ["소상공인", "버팀목자금", "코로나", "자영업자"], "source": "보조금24"},
    {"id": "s002", "name": "혁신Challenge! 창업도약패키지", "agency": "중소벤처기업부", "amount": "최대 1억원 (혁신창업기업 대상)", "supportType": "현금지원", "ageMin": 19, "ageMax": 99, "regions": ["전국"], "households": ["1인가구", "부부+자녀"], "jobs": ["소상공인", "프리랜서"], "incomeCriteria": "혁신창업기업, 창업 7년 이내", "deadline": "2026년 2~3월", "deadlineType": "yearly", "applyUrl": "https://doorn.k-startup.go.kr/", "contact": "1357-1000", "keywords": ["창업", "소상공인", "중소기업", "벤처", "패키지"], "source": "보조금24"},
    {"id": "s003", "name": "중소기업 청년 디지털 일자리 사업", "agency": "고용노동부", "amount": "월 최대 200만원 (채용기업 6개월 인건비 일부 지원)", "supportType": "현금지원", "ageMin": 19, "ageMax": 34, "regions": ["전국"], "households": ["1인가구", "부부+자녀"], "jobs": ["소상공인"], "incomeCriteria": "만 34세 이하 청년 채용 중소기업", "deadline": "2026년 연중", "deadlineType": "yearly", "applyUrl": "https://www.work.go.kr/", "contact": "1350", "keywords": ["청년", "디지털일자리", "중소기업", "채용"], "source": "보조금24"},
    # ── 장애인 ──
    {"id": "d001", "name": "장애인 활동지원서비스", "agency": "보건복지부", "amount": "활동지원사 방문 서비스 시간 제공 (소득·장애 정도 따라 차등)", "supportType": "서비스지원", "ageMin": 6, "ageMax": 64, "regions": ["전국"], "households": ["1인가구", "부부+자녀", "한부모", "다문화"], "jobs": ["직장인", "프리랜서", "무직", "전업주부", "구직자"], "incomeCriteria": "제외조건 없음(별도 선정 기준 있음)", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["장애인", "활동지원", "복지로", "돌봄"], "source": "보조금24"},
    {"id": "d002", "name": "장애인연금", "agency": "보건복지부", "amount": "월 최대 424,000원 (기초급여+부가급여)", "supportType": "현금지원", "ageMin": 18, "ageMax": 99, "regions": ["전국"], "households": ["1인가구", "부부+자녀", "한부모", "노인부부"], "jobs": ["연금수급자", "무직", "직장인"], "incomeCriteria": "소득인정액 기준중위소득 65% 이하 중증장애인", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["장애인", "장애인연금", "중증", "현금"], "source": "보조금24"},
    # ── 교육 ──
    {"id": "e001", "name": "국가장학금", "agency": "한국장학재단", "amount": "연간 최대 520만원 (소득·성적 기준 충족 시)", "supportType": "현금지원", "ageMin": 19, "ageMax": 28, "regions": ["전국"], "households": ["1인가구", "부부+자녀", "한부모", "다문화"], "jobs": ["학생", "직장인", "프리랜서"], "incomeCriteria": "가구소득 기준중위소득 200% 이하", "deadline": "1학기 12월, 2학기 6월", "deadlineType": "yearly", "applyUrl": "https://www.kosaf.go.kr/", "contact": "1599-2000", "keywords": ["장학금", "국가장학금", "교육", "학생", "대학생"], "source": "보조금24"},
    {"id": "e002", "name": "청년월세 한시 특별지원 (국토부 별도)", "agency": "국토교통부", "amount": "월 20만원 × 최대 12개월", "supportType": "현금지원", "ageMin": 19, "ageMax": 34, "regions": ["전국"], "households": ["1인가구"], "jobs": ["프리랜서", "구직자", "직장인"], "incomeCriteria": "부모와 별도 거주 만 19~34세, 소득인정액 중위소득 60% 이하", "deadline": "2026-12-31", "deadlineType": "yearly", "applyUrl": "https://www.bokjiro.go.kr/", "contact": "129", "keywords": ["청년", "월세", "주거지원", "1인가구", "국토부"], "source": "보조금24"},
    # ── 서울 특화 ──
    {"id": "seoul-001", "name": "서울 어르신 교통 지원", "agency": "서울시", "amount": "연 12만원 교통복지카드 충전", "supportType": "바우처", "ageMin": 65, "ageMax": 99, "regions": ["서울"], "households": ["노인부부", "1인가구", "부부+자녀"], "jobs": ["연금수급자", "무직"], "incomeCriteria": "만 65세 이상 서울 거주 어르신", "deadline": "상시", "deadlineType": "상시", "applyUrl": "https://traffic.seoul.go.kr/", "contact": "120", "keywords": ["서울", "어르신", "교통", "65세", "노인"], "source": "보조금24"},
    {"id": "seoul-002", "name": "서울 취약계층 난방비 지원", "agency": "서울시", "amount": "최대 40만원", "supportType": "현금지원", "ageMin": 0, "ageMax": 99, "regions": ["서울"], "households": ["1인가구", "부부+자녀", "한부모", "노인부부"], "jobs": ["무직", "프리랜서", "소상공인", "연금수급자"], "incomeCriteria": "기준중위소득 50% 이하 취약계층", "deadline": "2026년 1~3월", "deadlineType": "yearly", "applyUrl": "https://energy.seoul.go.kr/", "contact": "120", "keywords": ["서울", "난방비", "에너지", "취약계층"], "source": "보조금24"},
]

# ─── 정규화 맵 ────────────────────────────────────────────────────────────────
REGION_MAP = {"서울": "서울", "seoul": "서울", "부산": "부산", "busan": "부산", "대구": "대구", "daegu": "대구", "인천": "인천", "incheon": "인천", "광주": "광주", "gwangju": "광주", "대전": "대전", "daejeon": "대전", "울산": "울산", "ulsan": "울산", "세종": "세종", "sejong": "세종", "경기도": "경기도", "gyeonggi": "경기도", "경기": "경기도", "강원도": "강원도", "gangwon": "강원도", "강원": "강원도", "충청북도": "충청북도", "chungcheongbuk": "충청북도", "충북": "충청북도", "충청남도": "충청남도", "chungcheongnam": "충청남도", "충남": "충청남도", "전라북도": "전라북도", "jeollabuk": "전라북도", "전북": "전라북도", "전라남도": "전라남도", "jeollanam": "전라남도", "전남": "전라남도", "경상북도": "경상북도", "gyeongbuk": "경상북도", "경북": "경상북도", "경상남도": "경상남도", "gyeongnam": "경상남도", "경남": "경상남도", "제주": "제주", "jeju": "제주", "제주도": "제주", "전국": "전국", "korea": "전국", "한국": "전국"}
HOUSEHOLD_MAP = {"1인가구": "1인가구", "1인 가구": "1인가구", "혼자": "1인가구", "single": "1인가구", "부부+자녀": "부부+자녀", "부부와 자녀": "부부+자녀", "자녀있음": "부부+자녀", "family": "부부+자녀", "부부": "부부+자녀", "married": "부부+자녀", "한부모": "한부모", "한부모가정": "한부모", "다문화": "다문화", "다문화가정": "다문화", "노인부부": "노인부부", "고령부부": "노인부부", "노인": "노인부부"}
JOB_MAP = {"직장인": "직장인", "회사원": "직장인", "근로자": "직장인", "worker": "직장인", "프리랜서": "프리랜서", "자유업": "프리랜서", "freelancer": "프리랜서", "플랫폼노동자": "프리랜서", "소상공인": "소상공인", "자영업자": "소상공인", "사업주": "소상공인", "small biz": "소상공인", "학생": "학생", "대학생": "학생", "university student": "학생", "구직자": "구직자", "취업준비생": "구직자", "job seeker": "구직자", "unemployed": "구직자", "전업주부": "전업주부", "주부": "전업주부", "연금수급자": "연금수급자", "연금생활자": "연금수급자", "retired": "연금수급자", "특수고용": "특수고용", "특수형태근로종사자": "특수고용", "무직": "무직"}


@dataclass
class Benefit:
    id: str
    name: str
    agency: str
    amount: str
    support_type: str = ""
    support_type_ko: str = ""
    age_min: int = 0
    age_max: int = 99
    regions: list = field(default_factory=list)
    households: list = field(default_factory=list)
    jobs: list = field(default_factory=list)
    income_criteria: str = ""
    deadline: str = "상시"
    deadline_type: str = "상시"
    apply_url: str = ""
    contact: str = ""
    keywords: list = field(default_factory=list)
    source: str = "보조금24"
    is_expired: bool = False
    is_urgent: bool = False
    deadline_note: str = ""


def normalize_region(raw: str) -> str:
    r = raw.strip()
    return REGION_MAP.get(r, r)


def normalize_household(raw: str) -> str:
    r = raw.strip()
    return HOUSEHOLD_MAP.get(r, r)


def normalize_job(raw: str) -> str:
    r = raw.strip()
    return JOB_MAP.get(r, r)


@dataclass
class Profile:
    age: int
    region: str
    household: str
    income: Optional[float] = None
    job: str = "무직"


# ─── 매칭 엔진 ──────────────────────────────────────────────────────────────

def run_matching_engine(profile: Profile) -> list[Benefit]:
    results: list[Benefit] = []
    for b in BENEFITS_DATA:
        score = compute_score(b, profile)
        if score < 30:
            continue
        benefit = _to_benefit(b)
        results.append(benefit)
    results.sort(key=lambda x: (-has_amount_priority(x.amount), -x.is_urgent, -len(x.regions)))
    return results


def compute_score(b: dict, profile: Profile) -> int:
    score = 0
    if profile.age < b["ageMax"] and profile.age >= b["ageMin"]:
        score += 30
    else:
        return -999
    if profile.region in b.get("regions", []) or "전국" in b.get("regions", []):
        score += 20
    else:
        return -999
    if profile.household in b.get("households", []):
        score += 25
    else:
        return -999
    if profile.job in b.get("jobs", []):
        score += 20
    else:
        return -999
    return score


def has_amount_priority(amount: str) -> int:
    try:
        m = _re.search(r'(\d+)', str(amount))
        return int(m.group(1)) if m else -1
    except:
        return -1


def _to_benefit(raw: dict) -> Benefit:
    return Benefit(
        id=raw["id"], name=raw["name"], agency=raw["agency"], amount=raw.get("amount", ""),
        support_type=raw.get("supportType", "") or "",
        age_min=raw.get("ageMin", 0), age_max=raw.get("ageMax", 99),
        regions=raw.get("regions", []), households=raw.get("households", []), jobs=raw.get("jobs", []),
        income_criteria=raw.get("incomeCriteria", "") or "",
        deadline=raw.get("deadline", "상시"), deadline_type=raw.get("deadlineType", "상시"),
        apply_url=raw.get("applyUrl", "") or "",
        contact=raw.get("contact", "") or "",
        keywords=raw.get("keywords", []), source=raw.get("source", "보조금24") or "보조금24",
    )


# ─── 마감 체크 ──────────────────────────────────────────────────────────────

def check_deadline(deadline_str: str, deadline_type: str) -> tuple[bool, bool, str]:
    """returns (is_expired, is_urgent, note)."""
    if deadline_type == "상시":
        return False, False, ""
    if deadline_type in ("once", "once_done"):
        return False, False, "한 번만 신청하는 제도"
    try:
        dl = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        today = date.today()
        if dl < today:
            return True, False, "이미 마감"
        days_left = (dl - today).days
        if days_left <= 30:
            return False, True, f"마감 임박 ({days_left}일 남음)"
        return False, False, f"마감: {dl.strftime('%Y.%m.%d')}"
    except (ValueError, TypeError):
        return False, False, f"마감: {deadline_str}"


# ─── 결과 enrichment ──────────────────────────────────────────────────────────

def _enrich_results(raw_results: list[Benefit]) -> list[Benefit]:
    active = []
    expired = []
    for b in raw_results:
        is_expired, is_urgent, deadline_note = check_deadline(b.deadline, b.deadline_type)
        b.is_expired = is_expired
        b.is_urgent = is_urgent
        b.deadline_note = deadline_note
        if is_expired:
            expired.append(b)
        else:
            active.append(b)

    def _amount_sort(b: Benefit) -> int:
        m = _re.search(r'(\d+)', str(b.amount))
        return int(m.group(1)) if m else 0

    active.sort(key=lambda b: (-_amount_sort(b), -b.is_urgent))
    return active + expired


# ─── 테스트 헬퍼 ─────────────────────────────────────────────────────────────

def _make_profile(age: int, region: str, household: str, job: str, income: Optional[float] = None) -> Profile:
    return Profile(age=age, region=normalize_region(region), household=normalize_household(household), income=income, job=normalize_job(job))


def find_benefits_age34_seoul1p_freelance() -> list[Benefit]:
    return run_matching_engine(_make_profile(age=34, region="서울", household="1인가구", job="프리랜서"))


# ─── 직렬화 ─────────────────────────────────────────────────────────────────

def serialize_benefits(results: list[Benefit]) -> list[dict]:
    return [{"id": b.id, "name": b.name, "agency": b.agency, "amount": b.amount, "support_type": b.support_type, "income_criteria": b.income_criteria, "deadline": b.deadline, "deadline_type": b.deadline_type, "deadline_note": b.deadline_note, "is_expired": b.is_expired, "is_urgent": b.is_urgent, "apply_url": b.apply_url, "contact": b.contact, "keywords": b.keywords, "source": b.source} for b in results]
