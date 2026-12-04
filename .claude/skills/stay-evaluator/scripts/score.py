#!/usr/bin/env python3
"""stay-evaluator 점수 엔진.

필터(탈락 조건), 침대 차액 규칙, 베이지안 평균, 지표 점수, 근거 충족률, 순위, 보고서를
모두 코드로 계산한다. 사람(또는 Claude)이 암산한 숫자를 보고서에 쓰지 않는다.

사용법:
  python3 scripts/score.py                      # config.yaml의 trip_id 데이터로 보고서 생성
  python3 scripts/score.py --segment A          # 한 구간만
  python3 scripts/score.py --data DIR --out DIR # 다른 폴더(테스트용)
  python3 scripts/score.py --check              # 데이터 형식만 검사

입력: data/<trip_id>/<segment>/*.json (후보 1곳 = 파일 1개, 형식은 SKILL.md 참고)
출력: reports/<trip_id>/report.md, reports/<trip_id>/results.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import urllib.parse
import sys
from pathlib import Path

try:
    import yaml  # PyYAML
except ImportError:  # pragma: no cover
    sys.exit("PyYAML이 필요합니다: pip install pyyaml")

SKILL_DIR = Path(__file__).resolve().parent.parent

CATEGORY_LABELS = {
    "value": "가격 대비 성능",
    "clean": "청결",
    "noise": "소음·방음",
    "sleep": "침대·수면",
    "bath": "난방·온수·욕실",
    "location": "위치·이동",
    "parking": "주차",
    "staff": "직원·체크인",
    "amenities": "부대시설·조식",
    "cancel": "취소 정책",
    "cave": "동굴 객실",
    "reviews": "후기(평점·후기 수)",
}

# 지표 정의. method: mentions(후기 긍정/부정 횟수) | fact(사실 값) | analyst(근거 문장 필수 수동 점수)
# platform: 플랫폼 항목 점수(10점 만점) 중 섞어 쓸 항목 이름
INDICATORS: dict[str, dict] = {
    # 가격 대비 성능
    "value.price_level": {"label": "가격 수준", "method": "fact"},
    "value.quality": {"label": "평판 품질(베이지안 평점)", "method": "fact"},
    "value.hidden_costs": {"label": "숨은 비용", "method": "fact"},
    # 청결
    "clean.room": {"label": "객실 청결", "method": "mentions", "platform": "cleanliness"},
    "clean.bedding": {"label": "침구 청결", "method": "mentions", "platform": "cleanliness"},
    "clean.bathroom": {"label": "욕실 청결", "method": "mentions", "platform": "cleanliness"},
    "clean.odor_mold": {"label": "냄새·곰팡이", "method": "mentions", "platform": "cleanliness"},
    "clean.pests": {"label": "벌레·빈대", "method": "mentions", "platform": "cleanliness"},
    # 소음
    "noise.road": {"label": "도로 소음", "method": "mentions"},
    "noise.neighbors": {"label": "옆방·복도 소음", "method": "mentions"},
    "noise.venues": {"label": "주변 업소 소음", "method": "mentions"},
    "noise.night": {"label": "새벽 소음", "method": "mentions"},
    "noise.nye": {"label": "12/31 밤 소음", "method": "analyst"},
    # 수면
    "sleep.mattress": {"label": "매트리스", "method": "mentions"},
    "sleep.pillow_duvet": {"label": "베개·이불", "method": "mentions"},
    "sleep.bed_size": {"label": "침대 크기", "method": "mentions"},
    "sleep.room_temp": {"label": "실내 온도", "method": "mentions"},
    "sleep.darkness": {"label": "채광·암막", "method": "mentions"},
    # 난방·온수·욕실
    "bath.heating": {"label": "난방", "method": "mentions"},
    "bath.pressure": {"label": "수압", "method": "mentions"},
    "bath.hot_water": {"label": "온수 지속", "method": "mentions"},
    "bath.drainage": {"label": "배수", "method": "mentions"},
    "bath.private": {"label": "전용 욕실", "method": "fact"},
    # 위치
    "loc.transit": {"label": "대중교통", "method": "fact"},
    "loc.airport": {"label": "공항 이동", "method": "fact"},
    "loc.food": {"label": "주변 식당·마트", "method": "mentions", "platform": "location"},
    "loc.hills": {"label": "언덕·계단", "method": "mentions"},
    "loc.key_spot": {"label": "핵심 지점 거리", "method": "fact"},
    "loc.balloon": {"label": "열기구 픽업", "method": "fact"},
    "loc.snow_access": {"label": "눈길 접근성", "method": "fact"},
    "loc.ski_access": {"label": "리프트 접근 방식", "method": "fact"},
    "loc.area_fit": {"label": "선호 지역 적합도", "method": "fact"},
    # 주차
    "park.type": {"label": "주차 유형", "method": "fact"},
    "park.distance": {"label": "주차 도보 거리", "method": "fact"},
    "park.fee": {"label": "주차 1박 요금", "method": "fact"},
    "park.reservation": {"label": "주차 예약 필요", "method": "fact"},
    "park.winter_access": {"label": "겨울 진입로", "method": "fact"},
    # 직원·체크인
    "staff.friendliness": {"label": "친절·응대", "method": "mentions", "platform": "service"},
    "staff.late_checkin": {"label": "늦은 체크인", "method": "fact"},
    "staff.luggage": {"label": "짐 보관", "method": "fact"},
    "staff.problem_solving": {"label": "문제 해결", "method": "mentions", "platform": "service"},
    # 부대시설·조식
    "amen.breakfast": {"label": "조식", "method": "mentions"},
    "amen.wifi": {"label": "와이파이", "method": "mentions"},
    "amen.outlets": {"label": "콘센트", "method": "mentions"},
    "amen.elevator": {"label": "엘리베이터", "method": "fact"},
    "amen.ski_storage": {"label": "스키 보관실", "method": "fact"},
    # 동굴 객실
    "cave.genuine": {"label": "진짜 동굴 객실 여부", "method": "fact"},
    "cave.bookable": {"label": "예약 옵션이 동굴 객실인지", "method": "fact"},
    # 후기
    "rev.rating": {"label": "평점(베이지안)", "method": "fact"},
    "rev.volume": {"label": "후기 수", "method": "fact"},
    # 취소
    "cancel.deadline": {"label": "무료 취소 기한", "method": "fact"},
}

BED_CLASS_LABEL = {
    "two_beds": "침대 2개(보장)",
    "needs_check": "확인 필요",
    "one_bed": "침대 1개",
    "unknown": "미확인",
}


# --------------------------------------------------------------------------- 공통 수학
def clamp(x: float, lo: float = 0.0, hi: float = 5.0) -> float:
    return max(lo, min(hi, x))


def interp(x: float, points: list[tuple[float, float]]) -> float:
    """구간 선형 보간. points는 x 오름차순."""
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def bayes_mean(score10: float, count: int, prior10: float, m: float) -> float:
    """베이지안 평균: (v·R + m·C) / (v + m)."""
    count = max(0, int(count))
    return (count * score10 + m * prior10) / (count + m)


def platform_to_5(score10: float) -> float:
    """플랫폼 10점 점수를 0~5로: 6.0→0, 9.5→5 (0.7점당 1점)."""
    return clamp((score10 - 6.0) / 0.7)


def mention_to_5(pos: int, neg: int) -> float:
    """긍정·부정 언급 횟수를 0~5로(라플라스 보정): 언급 0건이면 2.5."""
    return 5.0 * (pos + 1) / (pos + neg + 2)


def krw_round(x: float) -> int:
    return int(math.floor(x + 0.5))


# --------------------------------------------------------------------------- 침대 문구 분류
_NUM = r"(\d+|one|two|three|four)"
_WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4}
_BED_KINDS = r"(?:extra[- ]large double|large double|double|queen|king|single|twin|full|bunk)"


def classify_bed_text(text: str | None) -> dict:
    """예약 옵션의 침대 구성 문구(객실명 아님)로 분류한다.

    반환: {"class": two_beds|needs_check|one_bed|unknown, "beds": n, "sofa": bool, "why": str}
    """
    if not text or not str(text).strip():
        return {"class": "unknown", "beds": 0, "sofa": False, "why": "침대 문구 없음"}
    t = str(text).lower()
    sofa = bool(re.search(r"sofa[ -]?bed|sofabed|çekyat|extra bed|rollaway|folding bed|camp bed|cot\b|간이\s*침대|소파\s*베드|엑스트라\s*베드", t))
    # 보장되지 않는 표현
    if re.search(r"\bor\b|/|either|on request|upon request|request|subject to availability|based on availability|또는|요청\s*시|선택", t):
        return {"class": "needs_check", "beds": 0, "sofa": sofa, "why": "선택형·요청형 문구(보장 아님)"}
    beds = 0
    for m in re.finditer(_NUM + r"\s+(?:x\s+)?" + _BED_KINDS + r"\s*beds?", t):
        n = m.group(1)
        beds += int(n) if n.isdigit() else _WORDNUM[n]
    # 한국어 표기: 싱글 침대 2개, 더블 침대 1개
    for m in re.finditer(r"(싱글|더블|퀸|킹|트윈)\s*(?:침대|베드)\s*(\d+)\s*개", t):
        beds += int(m.group(2))
    if beds == 0 and re.search(r"\btwin beds\b|\btwo single\b|트윈\s*베드\s*2|싱글\s*2", t):
        beds = 2
    if beds >= 2:
        return {"class": "two_beds", "beds": beds, "sofa": sofa, "why": f"침대 {beds}개 명시"}
    if beds == 1:
        why = "침대 1개" + (" + 소파베드/보조침대(침대 2개로 치지 않음)" if sofa else "")
        return {"class": "one_bed", "beds": 1, "sofa": sofa, "why": why}
    return {"class": "unknown", "beds": 0, "sofa": sofa, "why": "침대 개수를 읽을 수 없음"}


# --------------------------------------------------------------------------- 가격
class FX:
    def __init__(self, cfg: dict):
        self.rates = {k.upper(): float(v) for k, v in cfg["fx"]["to_krw"].items()}

    def to_krw(self, amount: float, currency: str) -> float:
        cur = currency.upper()
        if cur not in self.rates:
            raise ValueError(f"환율 없음: {cur}")
        return amount * self.rates[cur]


def option_price(opt: dict, nights: int, fx: FX) -> dict | None:
    """옵션의 1박 평균 원화(세금·필수요금 포함)를 계산한다. 가격 없으면 None."""
    p = opt.get("price")
    if not p or p.get("amount") in (None, ""):
        return None
    amount = float(p["amount"])
    per = p.get("per", "stay")
    total_local = amount * nights if per == "night" else amount
    extra_local = float(p.get("extra_local", 0) or 0)  # 현장 지불 세금 등(같은 통화)
    total_local += extra_local
    total_krw = fx.to_krw(total_local, p.get("currency", "KRW"))
    mandatory_krw = float(opt.get("mandatory_fees_krw", 0) or 0)  # 필수 갈라 디너 등
    total_krw += mandatory_krw
    return {
        "per_night_krw": krw_round(total_krw / nights),
        "total_krw": krw_round(total_krw),
        "total_local": round(total_local, 2),
        "currency": p.get("currency", "KRW"),
        "basis": p.get("basis", "unknown"),
        "taxes_included": p.get("taxes_included"),
        "checked_at": p.get("checked_at"),
        "source": p.get("source"),
        "mandatory_fees_krw": krw_round(mandatory_krw),
    }


def analyse_options(cand: dict, nights: int, fx: FX) -> list[dict]:
    out = []
    for opt in cand.get("options", []) or []:
        bed = classify_bed_text(opt.get("bed_text"))
        override = opt.get("bed_class_override")
        if override:
            if not opt.get("bed_override_reason"):
                raise ValueError(f"{cand['id']}: bed_class_override에는 bed_override_reason이 필요")
            bed = dict(bed, **{"class": override, "why": "수동 확인: " + opt["bed_override_reason"]})
        if opt.get("bed_class") and opt["bed_class"] != bed["class"] and not override:
            bed["conflict"] = f"입력 bed_class={opt['bed_class']} ↔ 문구 분류={bed['class']} (문구 분류 사용)"
        price = option_price(opt, nights, fx)
        out.append({
            "name": opt.get("name", ""),
            "bed_text": opt.get("bed_text"),
            "bed": bed,
            "price": price,
            "cancel_free_until": opt.get("cancel_free_until"),
            "cancel_text": opt.get("cancel_text"),
            "breakfast_included": opt.get("breakfast_included"),
            "available": opt.get("available", True),
            "cave": opt.get("cave"),
        })
    return out


def cheapest(opts: list[dict], classes: tuple[str, ...]) -> dict | None:
    pool = [o for o in opts if o["bed"]["class"] in classes and o["price"] and o.get("available", True) is not False]
    return min(pool, key=lambda o: o["price"]["per_night_krw"]) if pool else None


def bed_decision(diff: int | None, rule: dict) -> str:
    """차액(트윈−더블, 1박 원화)에 대한 규칙 결과."""
    if diff is None:
        return "no_compare"
    if diff <= rule["twin_if_diff_at_most_krw"]:
        return "twin"
    if diff < rule["double_ok_if_diff_at_least_krw"]:
        return "user_choice"
    return "double_ok"


DECISION_LABEL = {
    "twin": "침대 2개 선택(차액 ≤ 5만)",
    "user_choice": "둘 다 제시 — 사용자 결정(5만 초과 10만 미만)",
    "double_ok": "더블도 추천 가능(차액 ≥ 10만)",
    "no_compare": "비교 불가(가격 쌍 없음)",
    "twin_only": "트윈 가격만 있음",
    "double_only": "침대 1개 옵션만 있음",
}


# --------------------------------------------------------------------------- 평점
def normalized_ratings(cand: dict) -> list[dict]:
    out = []
    for r in cand.get("ratings", []) or []:
        if r.get("score") in (None, "") or not r.get("count"):
            continue
        scale = float(r.get("scale", 10))
        s10 = float(r["score"]) * 10.0 / scale
        cats = {k: float(v) * 10.0 / scale for k, v in (r.get("categories") or {}).items() if v not in (None, "")}
        out.append({"platform": r.get("platform"), "score10": s10, "count": int(r["count"]), "categories": cats})
    return out


def segment_prior(cands: list[dict], cfg: dict) -> float:
    b = cfg["bayes"]
    if b.get("prior_mean_10") not in (None, "auto"):
        return float(b["prior_mean_10"])
    vals = []
    for c in cands:
        rs = normalized_ratings(c)
        if rs:
            tot = sum(r["count"] for r in rs)
            vals.append(sum(r["score10"] * r["count"] for r in rs) / tot)
    return sum(vals) / len(vals) if len(vals) >= 3 else float(b["prior_fallback_10"])


def combined_rating(cand: dict, prior: float, m: float) -> dict | None:
    rs = normalized_ratings(cand)
    if not rs:
        return None
    tot = sum(r["count"] for r in rs)
    raw = sum(r["score10"] * r["count"] for r in rs) / tot
    adj = sum(bayes_mean(r["score10"], r["count"], prior, m) * r["count"] for r in rs) / tot
    cats: dict[str, list[tuple[float, int]]] = {}
    for r in rs:
        for k, v in r["categories"].items():
            cats.setdefault(k, []).append((bayes_mean(v, r["count"], prior, m), r["count"]))
    cat_adj = {k: sum(a * n for a, n in lst) / sum(n for _, n in lst) for k, lst in cats.items()}
    return {"raw10": raw, "adj10": adj, "count": tot, "platforms": [r["platform"] for r in rs], "categories_adj10": cat_adj}


# --------------------------------------------------------------------------- 사실(fact) 지표 점수표
def fact_score(ind: str, cand: dict, ctx: dict) -> tuple[float | None, str]:
    """사실 지표 점수. (점수 또는 None=정보 없음, 근거 문장)"""
    f = cand.get("facts", {}) or {}
    pk = f.get("parking", {}) or {}
    if ind == "value.price_level":
        p = ctx.get("per_night_krw")
        if p is None:
            return None, "가격 미확인"
        pts = [(50000, 5.0), (100000, 4.0), (150000, 3.0), (250000, 1.5), (500000, 0.0)]
        est = ctx.get("est_per_night_krw")
        if est is not None:
            # 참고가는 실제 날짜 가격보다 낮게 나오므로 보정 추정값으로 점수를 낸다
            # (가격 불확실성은 '가격 근거' 표시와 경고로 따로 알린다)
            return interp(est, pts), f"참고가 1박 {p:,}원 × 보정 {ctx['uplift']:.2f} = 추정 {est:,}원"
        s = interp(p, pts)
        return s, f"1박 {p:,}원"
    if ind == "value.quality":
        r = ctx.get("rating")
        if not r:
            return None, "평점 없음"
        return platform_to_5(r["adj10"]), f"베이지안 평점 {r['adj10']:.2f}/10 (원점수 {r['raw10']:.2f}, 후기 {r['count']}건)"
    if ind == "value.hidden_costs":
        known = f.get("extra_costs_known")
        if known is None:
            return None, "추가 비용 정보 없음"
        extra = float(f.get("extra_cost_krw_total", 0) or 0)
        p = ctx.get("total_krw")
        if extra == 0:
            return 5.0, "숨은 비용 없음(가격에 포함)"
        if not p:
            return 2.5, f"추가 비용 {extra:,.0f}원(비율 계산 불가)"
        ratio = extra / p
        s = 4.0 if ratio <= 0.05 else 2.5 if ratio <= 0.15 else 1.0
        return s, f"추가 비용 {extra:,.0f}원(숙박비의 {ratio*100:.1f}%)"
    if ind == "bath.private":
        v = f.get("private_bathroom")
        if v is None:
            return None, "정보 없음"
        return (5.0, "전용 욕실") if v else (1.0, "공용 욕실")
    if ind == "loc.transit":
        v = f.get("transit_walk_min")
        if v is None:
            return None, "정보 없음"
        s = interp(float(v), [(5, 5.0), (10, 4.0), (15, 3.0), (20, 2.0), (30, 1.0), (45, 0.0)])
        return s, f"철도역까지 도보 {v}분"
    if ind == "loc.airport":
        v = f.get("airport_min")
        if v is None:
            return None, "정보 없음"
        s = interp(float(v), [(30, 5.0), (45, 4.5), (60, 4.0), (75, 3.0), (90, 2.0), (120, 1.0), (150, 0.0)])
        return s, f"공항까지 약 {v}분({f.get('airport_mode', '이동수단 미기재')})"
    if ind == "loc.key_spot":
        v = f.get("key_spot_m")
        if v is None:
            return None, "정보 없음"
        s = interp(float(v), [(150, 5.0), (400, 4.0), (800, 3.0), (1500, 2.0), (3000, 1.0), (8000, 0.5)])
        return s, f"{ctx.get('key_spot', '핵심 지점')}까지 {v:,}m"
    if ind == "loc.balloon":
        v = f.get("balloon_pickup")
        if v is None:
            return None, "정보 없음"
        return (5.0, "열기구 호텔 픽업 가능") if v else (1.0, "열기구 픽업 불가")
    if ind == "loc.snow_access":
        v = f.get("snow_access")
        table = {"easy": (5.0, "제설된 평탄 도로"), "moderate": (3.0, "완만한 경사·제설 보통"),
                 "hard": (1.0, "급경사·좁은 길·체인 필요")}
        return table.get(v, (None, "정보 없음"))
    if ind == "loc.ski_access":
        v = f.get("ski_access")
        table = {"ski_in_out": (5.0, "스키 인·아웃(숙소에서 바로 슬로프)"), "walk": (4.0, "리프트까지 도보"),
                 "shuttle": (3.0, "숙소 셔틀로 리프트 이동"), "car": (1.5, "차로 이동(주차 필요)")}
        return table.get(v, (None, "정보 없음"))
    if ind == "loc.area_fit":
        af = ctx.get("area_fit")
        if not af:
            return None, "정보 없음(좌표 없음)"
        return af["score"], af["why"]
    if ind == "amen.ski_storage":
        v = f.get("ski_storage")
        if v is None:
            return None, "정보 없음"
        return (5.0, "스키 보관실·락커 있음") if v else (2.0, "스키 보관실 없음")
    if ind == "cave.genuine":
        v = f.get("cave")
        table = {"genuine": (5.0, "암반을 파낸 진짜 동굴 객실"), "partial": (3.0, "일부 객실만 동굴(객실별 확인 필요)"),
                 "cave_style": (1.0, "석조 건물의 '동굴 스타일' 객실"), "none": (0.0, "일반 객실")}
        r = table.get(v)
        if not r:
            return None, "정보 없음"
        return r[0], r[1] + (f" — {f['cave_note']}" if f.get("cave_note") else "")
    if ind == "cave.bookable":
        ch = ctx.get("chosen_cave")
        if ch is None:
            return None, "예약 옵션의 동굴 여부 미확인"
        return (5.0, "점수에 쓴 예약 옵션 자체가 동굴 객실") if ch else (0.0, "점수에 쓴 예약 옵션은 동굴 객실이 아님")
    if ind == "rev.rating":
        r = ctx.get("rating")
        if not r:
            return None, "평점 없음"
        return platform_to_5(r["adj10"]), f"베이지안 평점 {r['adj10']:.2f}/10 (원점수 {r['raw10']:.2f}, 후기 {r['count']}건)"
    if ind == "rev.volume":
        r = ctx.get("rating")
        if not r:
            return None, "평점 없음"
        n = r["count"]
        s = interp(float(n), [(0, 0.0), (10, 1.5), (30, 2.5), (100, 3.5), (300, 4.5), (1000, 5.0)])
        return s, f"후기 {n:,}건({', '.join(str(p) for p in r['platforms'])})"
    if ind == "park.type":
        v = pk.get("type")
        table = {
            "free_onsite": (5.0, "무료 자체 주차"),
            "near_cheap": (4.0, "매우 가까운 저렴한 주차"),
            "near_expensive": (2.5, "가깝지만 비싼 주차"),
            "near_fee_unknown": (3.0, "자체·인접 유료 주차(요금 미확인)"),
            "far_or_uncertain": (1.0, "멀거나 불확실한 주차"),
            "none": (0.0, "주차 방법 없음"),
        }
        return table.get(v, (None, "정보 없음"))
    if ind == "park.distance":
        v = pk.get("walk_m")
        if v is None:
            return None, "정보 없음"
        s = interp(float(v), [(0, 5.0), (100, 4.5), (200, 4.0), (500, 2.5), (1000, 1.0), (2000, 0.0)])
        return s, f"주차 위치까지 도보 {v}m"
    if ind == "park.fee":
        v = pk.get("fee_krw_per_night")
        if v is None:
            return None, "정보 없음"
        s = interp(float(v), [(0, 5.0), (10000, 4.0), (20000, 3.0), (35000, 1.5), (60000, 0.5)])
        return s, f"1박 {float(v):,.0f}원"
    if ind == "park.reservation":
        v = pk.get("reservation")
        table = {"not_needed": (5.0, "예약 불필요"), "guaranteed_with_request": (3.5, "요청 시 확보"),
                 "limited": (2.0, "자리 제한·선착순")}
        return table.get(v, (None, "정보 없음"))
    if ind == "park.winter_access":
        v = pk.get("winter_access")
        table = {"easy": (5.0, "평탄·포장·제설"), "moderate": (3.0, "완만한 경사"), "hard": (1.0, "급경사·좁은 골목")}
        return table.get(v, (None, "정보 없음"))
    if ind == "staff.late_checkin":
        v = f.get("late_checkin")
        table = {"24h": (5.0, "24시간 프런트"), "arranged": (4.0, "늦은 체크인 사전 조율 가능"),
                 "limited": (1.5, "체크인 시간 제한")}
        return table.get(v, (None, "정보 없음"))
    if ind == "staff.luggage":
        v = f.get("luggage_storage")
        if v is None:
            return None, "정보 없음"
        return (5.0, "짐 보관 가능") if v else (1.0, "짐 보관 불가")
    if ind == "amen.elevator":
        v = f.get("elevator")
        if v is None:
            return None, "정보 없음"
        return (5.0, "엘리베이터 있음") if v else (1.5, "엘리베이터 없음(계단)")
    if ind == "cancel.deadline":
        v = ctx.get("cancel_days")
        if v is None and ctx.get("cancel_free_no_deadline"):
            # '무료 취소' 표시만 있고 마감일을 모름 → 중간 점수, 근거는 절반만 인정
            return 3.0, "무료 취소 표시(마감일 미확인)", 0.5
        if v is None:
            return None, "정보 없음"
        if v < 0:
            return 0.0, "환불 불가"
        s = interp(float(v), [(0, 2.0), (1, 3.0), (3, 4.0), (7, 5.0)])
        return s, f"체크인 {v}일 전까지 무료 취소"
    raise KeyError(ind)


FREE_CANCEL_RX = re.compile(r"free cancel|무료\s*취소", re.I)


def free_cancel_no_deadline(opt: dict | None) -> bool:
    return bool(opt and not opt.get("cancel_free_until") and opt.get("cancel_text")
                and FREE_CANCEL_RX.search(str(opt["cancel_text"])))


def cancel_days(opt: dict | None, checkin: dt.date) -> int | None:
    if not opt:
        return None
    if opt.get("cancel_text") and re.search(r"non[- ]?refundable|환불\s*불가", str(opt["cancel_text"]), re.I):
        return -1
    u = opt.get("cancel_free_until")
    if not u:
        return None
    d = dt.date.fromisoformat(str(u)[:10])
    return (checkin - d).days


# --------------------------------------------------------------------------- 지표 점수
def indicator_list(seg: dict, cfg: dict) -> dict[str, list[str]]:
    sets = cfg["indicator_sets"]
    weights = cfg["weights"][seg["profile"]]
    out = {}
    for cat, w in weights.items():
        if w <= 0:
            continue
        ov = (seg.get("indicator_overrides") or {}).get(cat)
        if ov is not None:
            inds = list(ov)
        else:
            inds = list(seg["location_indicators"]) if cat == "location" else list(sets[cat])
        inds += list((seg.get("extra_indicators") or {}).get(cat, []))
        out[cat] = inds
    return out


def score_indicator(ind: str, cand: dict, ctx: dict, cfg: dict) -> dict:
    meta = INDICATORS[ind]
    neutral = cfg["evidence"]["neutral_score"]
    if meta["method"] == "fact":
        res = fact_score(ind, cand, ctx)
        s, why = res[0], res[1]
        ev = res[2] if len(res) > 2 else 1.0
        if s is None:
            return {"score": neutral, "evidence": 0.0, "why": "정보 없음 — " + why}
        return {"score": round(s, 3), "evidence": ev, "why": why}
    if meta["method"] == "analyst":
        a = (cand.get("analyst") or {}).get(ind)
        if not a:
            return {"score": neutral, "evidence": 0.0, "why": "정보 없음"}
        if not a.get("reason"):
            raise ValueError(f"{cand['id']}: analyst 지표 {ind}에는 reason이 필요")
        return {"score": clamp(float(a["score"])), "evidence": 1.0, "why": a["reason"]}
    # mentions
    mm = (cand.get("mentions") or {}).get(ind) or {}
    pos, neg = int(mm.get("pos", 0) or 0), int(mm.get("neg", 0) or 0)
    plat = None
    pname = meta.get("platform")
    r = ctx.get("rating")
    if pname and r and pname in r["categories_adj10"]:
        plat = platform_to_5(r["categories_adj10"][pname])
    parts, ev = [], 0.0
    if pos + neg > 0:
        ms = mention_to_5(pos, neg)
        parts.append(ms)
        ev = 1.0
    if plat is not None:
        parts.append(plat)
        ev = max(ev, cfg["evidence"]["platform_only_weight"])
    if not parts:
        return {"score": neutral, "evidence": 0.0, "why": "정보 없음(언급 0건)"}
    s = sum(parts) / len(parts)
    why = f"긍정 {pos} · 부정 {neg}"
    if plat is not None:
        why += f" · 플랫폼 {pname} {r['categories_adj10'][pname]:.2f}/10(보정)"
    if mm.get("note"):
        why += f" — {mm['note']}"
    return {"score": round(s, 3), "evidence": ev, "why": why}


# --------------------------------------------------------------------------- 후보 평가
def haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> int:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return int(round(2 * r * math.asin(math.sqrt(a))))


def area_fit(cand: dict, seg: dict) -> dict | None:
    """구간의 area_rule(피할 지점 반경·선호 지역)로 위치 적합도를 계산한다."""
    rule = seg.get("area_rule")
    coord = cand.get("coord") or [None, None]
    if not rule or coord[0] is None:
        return None
    av = rule.get("avoid") or {}
    d = haversine_m(coord[0], coord[1], av["coord"][0], av["coord"][1]) if av.get("coord") else None
    text = " ".join(str(x) for x in (cand.get("area"), cand.get("name"), cand.get("address")) if x)
    pref = bool(rule.get("preferred_regex") and re.search(rule["preferred_regex"], text, re.I))
    out = {"dist_m": d, "preferred": pref, "excluded": bool(d is not None and d < av.get("within_m", 0))}
    where = f"{av.get('name', '피할 지점')}에서 직선 {d:,}m" if d is not None else ""
    if out["excluded"]:
        out.update(score=0.0, why=f"{where} — {av.get('within_m'):,}m 이내(피할 구역)")
    elif pref:
        out.update(score=5.0, why=f"선호 지역({rule.get('preferred_label', '선호 지역')}) · {where}")
    else:
        out.update(score=3.0, why=f"선호 지역 밖 · {where}")
    return out


def evaluate(cand: dict, seg: dict, cfg: dict, fx: FX, prior: float) -> dict:
    checkin = dt.date.fromisoformat(seg["checkin"])
    checkout = dt.date.fromisoformat(seg["checkout"])
    nights = (checkout - checkin).days
    budget = cfg["budget"]
    rule = cfg["bed_rule"]
    rating = combined_rating(cand, prior, cfg["bayes"]["m_reviews"])
    opts = analyse_options(cand, nights, fx)

    elim, warn = [], []
    over_budget = None
    special = cand.get("special") or None
    special_ok = False
    if special:
        st = special.get("type")
        if st in budget.get("special_forbidden_types", []):
            warn.append(f"특별 경험 사유 '{st}'는 예외 불가(뷰·고급스러움)")
        elif st in budget["special_allowed_types"]:
            special_ok = bool(special.get("evidence"))
            if not special_ok:
                warn.append("특별 경험 근거(후기·원문) 없음 → 예외 불가")
        else:
            warn.append(f"알 수 없는 특별 경험 유형 '{st}'")

    def within(p: int) -> str:
        if p <= budget["cap_per_night_krw"]:
            return "regular"
        if p <= budget["special_cap_per_night_krw"] and special_ok:
            return "special"
        return "over"

    pref = seg.get("prefer_option_flag")  # 예: "cave" — 이 표시가 있는 예약 옵션을 먼저 고른다(예산 안일 때)

    def pick(classes: tuple[str, ...]) -> dict | None:
        if pref:
            c = cheapest([o for o in opts if o.get(pref)], classes)
            if c and within(c["price"]["per_night_krw"]) != "over":
                return c
        return cheapest(opts, classes)

    twin = pick(("two_beds",))
    twin_chk = None if twin else pick(("needs_check",))
    twin_like = twin or twin_chk
    double = pick(("one_bed",))
    diff = None
    if twin_like and double:
        diff = twin_like["price"]["per_night_krw"] - double["price"]["per_night_krw"]
    decision = bed_decision(diff, rule)
    if diff is None:
        decision = "twin_only" if twin_like else ("double_only" if double else "no_compare")

    # 대표 옵션(점수에 쓰는 가격) 고르기
    basis, chosen = None, None
    if twin_like and twin_like["price"]:
        t_band = within(twin_like["price"]["per_night_krw"])
        if t_band != "over":
            basis, chosen = "twin", twin_like
        elif double and decision in ("user_choice", "double_ok") and within(double["price"]["per_night_krw"]) != "over":
            basis, chosen = "double", double
            if decision == "user_choice":
                warn.append("트윈은 예산 초과, 더블(같이 자기)은 예산 안 — 사용자 결정 필요")
    elif any(o["bed"]["class"] in ("two_beds", "needs_check") for o in opts):
        warn.append("침대 2개 옵션은 있으나 가격 미확인")
    elif double and double["price"]:
        basis, chosen = "double_only", double
    unknown_bed = cheapest(opts, ("unknown",))
    if chosen is None and twin_like is None and double is None and unknown_bed:
        # 객실을 특정하지 않은 가격(예: '최저가'). 침대 구성 미확인으로 표시하고 가격 수준만 반영
        if within(unknown_bed["price"]["per_night_krw"]) != "over":
            basis, chosen = "unknown_bed", unknown_bed
            warn.append("객실 미지정 가격(침대 구성 미확인)")
        else:
            pass  # 아래에서 예산 초과로 탈락 처리

    price_known = chosen is not None and chosen["price"] is not None
    if not price_known:
        over_opt = twin_like if (twin_like and twin_like["price"]) else (
            unknown_bed if (unknown_bed and twin_like is None and double is None) else None)
        if over_opt:
            pn = over_opt["price"]["per_night_krw"]
            over_budget = pn
            ref = REF_TAG.get(over_opt["price"]["basis"], "(참고 가격 기준)")
            elim.append(f"예산 초과{ref}: 1박 {pn:,}원 > 상한 {budget['cap_per_night_krw']:,}원"
                        + (f"·특별 예외 상한 {budget['special_cap_per_night_krw']:,}원" if special_ok else ""))
        elif not any(o["price"] for o in opts):
            warn.append("가격 미확인 — 예산 필터 적용 불가")
    band = within(chosen["price"]["per_night_krw"]) if price_known else None
    if band == "over":
        pn = chosen["price"]["per_night_krw"]
        over_budget = pn
        ref = REF_TAG.get(chosen["price"]["basis"], "(참고 가격 기준)")
        elim.append(f"예산 초과{ref}: 1박 {pn:,}원 > 상한 {budget['cap_per_night_krw']:,}원")
    if price_known and chosen["price"]["basis"] == "neighbor_dated":
        warn.append("다른 날짜(인접 구간)에 조회한 가격 — 이 구간 날짜로 재확인 필요(연말은 더 비쌀 수 있음)")
    elif price_known and chosen["price"]["basis"] != "dated":
        warn.append("날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인")

    # 재고
    avd = cand.get("availability") or {}
    av = avd.get("status", "unknown")
    if av == "sold_out":
        elim.append("해당 날짜 예약 불가(매진)")
    elif av == "closed":
        elim.append("해당 날짜 영업 안 함" + (f" — {avd['note']}" if avd.get("note") else ""))
    elif av != "available":
        warn.append("해당 날짜 재고 미확인")

    # 심각 문제
    rf_cfg = cfg["red_flags"]
    for rf in cand.get("red_flags", []) or []:
        if rf.get("dismissed"):
            continue  # 인용문 확인 결과 오탐(사유는 dismissed에 기록)
        label = rf_cfg["types"].get(rf.get("type"), rf.get("type"))
        n = int(rf.get("recent_count", 0) or 0)
        tag = "(자동 탐지)" if rf.get("auto") else ""
        if n >= rf_cfg["repeat_min_recent"]:
            elim.append(f"최근 후기 반복 문제{tag}: {label} {n}건")
        elif n > 0:
            warn.append(f"최근 후기 단발 문제{tag}: {label} {n}건")

    # 위치 규칙(예: 탁심 광장 반경 제외)
    af = area_fit(cand, seg)
    if af and af["excluded"]:
        av_rule = seg["area_rule"]["avoid"]
        elim.append(f"{av_rule.get('name')} {av_rule.get('within_m'):,}m 이내(직선 {af['dist_m']:,}m) — "
                    f"{av_rule.get('reason', '위치 조건')}")
    elif af and not af["preferred"] and seg["area_rule"].get("non_preferred") == "eliminate":
        elim.append(f"선호 지역({seg['area_rule'].get('preferred_label', '선호 지역')}) 밖 — "
                    f"{seg['area_rule']['avoid'].get('reason', '위치 조건')}")

    # 주차(렌터카 구간)
    if seg.get("car"):
        ptype = ((cand.get("facts") or {}).get("parking") or {}).get("type")
        if ptype == "none":
            elim.append("주차 방법 없음(렌터카 구간)")
        elif ptype is None:
            warn.append("주차 정보 미확인")

    # 침대 경고
    if basis == "twin" and chosen["bed"]["class"] == "needs_check":
        warn.append("침대 2개 보장 아님(확인 필요) — 문의문 참고")
    for o in opts:
        if o["bed"].get("sofa"):
            warn.append(f"'{o['name']}': 소파베드·보조침대 포함 — 침대 2개로 치지 않음")
        if o["bed"].get("conflict"):
            warn.append(f"'{o['name']}': {o['bed']['conflict']}")

    # 실물 객실 유형(참고): 예약 옵션 문구가 아니므로 침대 판정에는 쓰지 않고 경고·안내에만 쓴다
    rt = []
    for r in cand.get("room_types", []) or []:
        c = classify_bed_text(r.get("bed_text"))
        rt.append({"name": r.get("name"), "bed_text": r.get("bed_text"), "class": c["class"], "sofa": c["sofa"]})
    twin_types = [r for r in rt if r["class"] == "two_beds"]
    if rt and not twin_types and not any(o["bed"]["class"] in ("two_beds", "needs_check") for o in opts):
        warn.append("트윈(침대 2개) 객실 유형이 보이지 않음 — 침대 1개 객실만 있을 수 있음")
    elif twin_types and basis in (None, "unknown_bed", "double_only"):
        warn.append("트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요")

    # 지표 점수
    up = (cfg.get("_uplift") or {}).get("factor", 1.0) or 1.0
    est = None
    if price_known and chosen["price"]["basis"] == "reference" and up != 1.0:
        est = krw_round(chosen["price"]["per_night_krw"] * up)
        if band == "regular" and est > budget["cap_per_night_krw"]:
            warn.append(f"참고가 보정 추정 1박 {est:,}원 → 날짜 가격은 예산 초과 가능성")
    ctx = {
        "rating": rating,
        "per_night_krw": chosen["price"]["per_night_krw"] if price_known else None,
        "est_per_night_krw": est,
        "uplift": up,
        "total_krw": chosen["price"]["total_krw"] if price_known else None,
        "cancel_days": cancel_days(chosen, checkin) if chosen else None,
        "cancel_free_no_deadline": free_cancel_no_deadline(chosen),
        "key_spot": seg.get("key_spot"),
        "area_fit": af,
        "chosen_cave": chosen["cave"] if chosen else None,
    }
    weights = cfg["weights"][seg["profile"]]
    cats = {}
    total, cov_num, cov_den = 0.0, 0.0, 0.0
    for cat, inds in indicator_list(seg, cfg).items():
        w = weights[cat]
        rows = {ind: score_indicator(ind, cand, ctx, cfg) for ind in inds}
        mean5 = sum(r["score"] for r in rows.values()) / len(rows)
        pts = w * mean5 / 5.0
        total += pts
        for r in rows.values():
            cov_num += (w / len(rows)) * r["evidence"]
            cov_den += w / len(rows)
        cats[cat] = {"weight": w, "points": round(pts, 2), "mean5": round(mean5, 3), "indicators": rows}
    coverage = 100.0 * cov_num / cov_den if cov_den else 0.0
    if coverage < cfg["evidence"]["min_coverage_pct"]:
        warn.append(f"근거 충족률 {_cov(coverage)}% < {cfg['evidence']['min_coverage_pct']}% — 최종 추천 제외")

    status = "eliminated" if elim else ("special" if band == "special" else "regular")
    return {
        "id": cand["id"],
        "name": cand.get("name"),
        "segment": seg["id"],
        "area": cand.get("area"),
        "type": cand.get("type"),
        "character": cand.get("character", []),
        "links": cand.get("links", {}),
        "status": status,
        "eliminated_reasons": elim,
        "over_budget_per_night_krw": over_budget,
        "warnings": sorted(set(warn), key=warn.index),
        "total": round(total, 2),
        "coverage_pct": round(coverage, 1),
        "categories": cats,
        "rating": rating,
        "nights": nights,
        "bed": {
            "basis": basis,
            "decision": decision,
            "diff_per_night_krw": diff,
            "twin": twin_like and {"name": twin_like["name"], "bed_text": twin_like["bed_text"],
                                   "class": twin_like["bed"]["class"], "price": twin_like["price"]},
            "double": double and {"name": double["name"], "bed_text": double["bed_text"], "price": double["price"]},
        },
        "chosen": chosen and {"name": chosen["name"], "bed_text": chosen["bed_text"], "bed_class": chosen["bed"]["class"],
                              "price": chosen["price"], "cancel_free_until": chosen["cancel_free_until"],
                              "cancel_text": chosen["cancel_text"], "breakfast_included": chosen["breakfast_included"],
                              "cave": chosen["cave"]},
        "options": opts,
        "room_types": rt,
        "parking": ((cand.get("facts") or {}).get("parking") or {}) if seg.get("car") else None,
        "special": special if special_ok else None,
        "pros": cand.get("pros", []),
        "cons": cand.get("cons", []),
        "check_before_booking": cand.get("check_before_booking", []),
        "view_note": cand.get("view_note"),
        "segment_checks": cand.get("segment_checks", {}),
        "review_sample": cand.get("review_sample"),
        "ratings_cross_check": cand.get("ratings_cross_check", []),
        "availability": cand.get("availability"),
        "inquiry_needed": inquiry_needed(cand, chosen, seg),
    }


def inquiry_needed(cand: dict, chosen: dict | None, seg: dict) -> list[str]:
    """영어 문의문에 넣을 질문 목록(정보가 비거나 보장되지 않는 것만)."""
    q = []
    f = cand.get("facts", {}) or {}
    if not chosen or chosen["bed"]["class"] != "two_beds":
        q.append("beds")
    if not chosen or not chosen["price"] or chosen["price"]["basis"] != "dated":
        q.append("price")
    if seg["id"] in ("A",) and f.get("late_checkin") not in ("24h", "arranged"):
        q.append("late_checkin")
    if seg.get("car") and ((f.get("parking") or {}).get("type") in (None, "far_or_uncertain")
                           or (f.get("parking") or {}).get("winter_access") is None):
        q.append("parking")
    if seg["id"] == "B" and f.get("balloon_pickup") is None:
        q.append("balloon")
    if seg["id"] == "C" and (f.get("key_spot_m") is None or f.get("snow_access") is None):
        q.append("ski")
    if seg["id"] == "D":
        q.append("nye")
    if seg["id"] in ("C", "D") and f.get("luggage_storage") is None:
        q.append("luggage")
    return q


INQ_TEXT = {
    "beds": "Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? "
            "A sofa bed or extra bed would not work for us. Which room type should we book to be sure?",
    "price": "What is the total price for these dates, including all taxes, city tax and fees?",
    "late_checkin": "Our friend lands at Istanbul Airport (IST) at 20:00, so we will arrive around 22:00–23:00. "
                    "Is late check-in possible, and is the reception open at that time?",
    "parking": "We will have a rental car. Where can we park (on site or nearby), how far is it on foot, "
               "how much per night, and do we need to reserve? Is the access road steep or narrow in snow?",
    "balloon": "Do hot-air balloon operators pick up guests directly from your hotel in the early morning?",
    "ski": "How far is the hotel from the nearest ski lift, and is there a shuttle? "
           "Are the access roads cleared of snow, or will we need snow chains?",
    "nye": "Is there a mandatory New Year's Eve gala dinner or any extra charge for the night of 31 December? "
           "How noisy is the area around the hotel on New Year's Eve?",
    "luggage": "Can we leave our luggage at the hotel after check-out until the evening?",
}


def inquiry_text(ev: dict, seg: dict) -> str:
    if not ev["inquiry_needed"]:
        return ""
    ci = dt.date.fromisoformat(seg["checkin"]).strftime("%d %B %Y")
    co = dt.date.fromisoformat(seg["checkout"]).strftime("%d %B %Y")
    lines = [
        f"Subject: Room question – {ci} to {co}, 2 adults, 1 room",
        "",
        f"Hello {ev['name']} team,",
        "",
        f"We are two adults planning to stay from {ci} to {co} ({ev['nights']} night(s), 1 room). "
        "Before booking, could you please confirm the following?",
        "",
    ]
    for i, k in enumerate(ev["inquiry_needed"], 1):
        lines.append(f"{i}. {INQ_TEXT[k]}")
    lines += ["", "Thank you very much. We look forward to your reply.", "Best regards"]
    return "\n".join(lines)


# --------------------------------------------------------------------------- 구간 순위
def rank_segment(evs: list[dict], seg: dict, cfg: dict) -> dict:
    rule = cfg["bed_rule"]
    budget = cfg["budget"]
    min_cov = cfg["evidence"]["min_coverage_pct"]
    regular = [e for e in evs if e["status"] == "regular"]
    # 침대 1개만 있는 숙소는 트윈 숙소와 교차 비교로 판정
    twin_pool = sorted([e for e in regular if e["bed"]["basis"] in ("twin",)], key=lambda e: (-e["total"], _price(e)))
    ref_twin = twin_pool[0] if twin_pool else None
    for e in regular:
        has_twin_type = any(r["class"] in ("two_beds", "needs_check") for r in e.get("room_types") or [])
        if e["bed"]["basis"] == "double_only" and has_twin_type:
            e["warnings"].append("트윈 객실 유형은 있으나 그 날짜 가격 미확인 — 표시 가격·점수는 더블 기준")
            continue
        if e["bed"]["basis"] == "double_only" and e["chosen"] and e["chosen"]["price"]:
            if ref_twin and ref_twin["chosen"]["price"]:
                d = ref_twin["chosen"]["price"]["per_night_krw"] - e["chosen"]["price"]["per_night_krw"]
                dec = bed_decision(d, rule)
                e["bed"]["cross"] = {"vs": ref_twin["id"], "diff_per_night_krw": d, "decision": dec}
                if dec == "twin":
                    e["status"] = "eliminated"
                    e["eliminated_reasons"].append(
                        f"침대 1개뿐이고 트윈 숙소({ref_twin['name']})와 차액 {d:,}원 ≤ 5만 → 트윈 우선")
                elif dec == "user_choice":
                    e["warnings"].append(f"침대 1개뿐 — 트윈 1순위와 차액 {d:,}원(사용자 결정)")
                else:
                    e["warnings"].append(f"침대 1개뿐 — 트윈 1순위보다 {d:,}원 저렴(더블 추천 가능)")
            else:
                e["warnings"].append("침대 1개뿐 — 비교할 트윈 숙소 없음")
    regular = [e for e in evs if e["status"] == "regular"]
    ok_all = sorted([e for e in regular if e["coverage_pct"] >= min_cov],
                    key=lambda e: (-e["total"], _price(e), -e["coverage_pct"]))
    req_av = bool(cfg["evidence"].get("require_confirmed_availability"))
    ok = [e for e in ok_all if _available(e)] if req_av else ok_all
    unconfirmed = [e for e in ok_all if not _available(e)] if req_av else []
    low_cov = [e for e in regular if e["coverage_pct"] < min_cov]
    picks = []
    if ok:
        first = ok[0]
        picks.append({"rank": 1, "id": first["id"], "why": "총점 최고"})
        second, why = None, ""
        for e in ok[1:]:
            p1, p2 = _price(first), _price(e)
            price_diff = (p1 < 10**12 and p2 < 10**12 and abs(p2 - p1) / p1 >= 0.25)
            char_diff = (e.get("area") != first.get("area")) or (e.get("type") != first.get("type")) or \
                        (set(e.get("character", [])) != set(first.get("character", [])))
            if price_diff or char_diff:
                second = e
                why = "가격대가 다른 대안" if price_diff else "성격(지역·유형)이 다른 대안"
                break
        if not second and len(ok) > 1:
            second, why = ok[1], "차순위(가격·성격 차이가 큰 후보 없음)"
        if second:
            picks.append({"rank": 2, "id": second["id"], "why": why})
    specials_all = sorted([e for e in evs if e["status"] == "special" and e["coverage_pct"] >= min_cov],
                          key=lambda e: -e["total"])
    specials = [e for e in specials_all if _available(e)] if req_av else specials_all
    unconfirmed += [e for e in specials_all if e not in specials]
    special_pick = None
    if specials:
        sp = specials[0]
        base = next((e for e in ok), None)
        extra = None
        if base and sp["chosen"] and base["chosen"] and sp["chosen"]["price"] and base["chosen"]["price"]:
            extra = sp["chosen"]["price"]["total_krw"] - base["chosen"]["price"]["total_krw"]
        special_pick = {"id": sp["id"], "extra_vs_best_total_krw": extra, "vs": base["id"] if base else None}

    # 최종 후보끼리 트윈−더블 교차 비교
    finals = [next(e for e in evs if e["id"] == p["id"]) for p in picks]
    if special_pick:
        finals.append(next(e for e in evs if e["id"] == special_pick["id"]))
    cross = []
    for a in finals:
        for b in finals:
            ta, db = a["bed"]["twin"], b["bed"]["double"]
            if ta and db and ta["price"] and db["price"]:
                d = ta["price"]["per_night_krw"] - db["price"]["per_night_krw"]
                cross.append({"twin_of": a["id"], "double_of": b["id"], "diff_per_night_krw": d,
                              "decision": bed_decision(d, rule)})

    # 부족 시 완화 제안
    relax = []
    if len(picks) < 2:
        over = [e["over_budget_per_night_krw"] for e in evs
                if e.get("over_budget_per_night_krw") and len(e["eliminated_reasons"]) == 1]  # 예산만이 탈락 사유인 곳
        if over:
            relax.append(f"1박 상한을 {min(over):,}원으로 올리면 예산 초과로 빠진 후보 중 최소 1곳이 다시 들어옵니다.")
        if low_cov:
            relax.append("근거 충족률 미달 후보: " + ", ".join(f"{e['name']}({_cov(e['coverage_pct'])}%)" for e in low_cov)
                         + " — 후기·사실 정보를 더 모으면 추천 대상이 됩니다.")
        bedx = [e for e in evs if any("트윈 우선" in r for r in e["eliminated_reasons"])]
        if bedx:
            relax.append("침대 1개(같이 자기)를 허용하면 들어오는 후보: " + ", ".join(e["name"] for e in bedx))
        if unconfirmed:
            relax.append("예약 가능 여부 미확인 후보: " + ", ".join(e["name"] for e in unconfirmed)
                         + " — 날짜를 넣어 예약 가능·가격·침대 문구를 확인하면 추천 대상이 됩니다.")
        unk = [e for e in evs if "가격 미확인 — 예산 필터 적용 불가" in e["warnings"]]
        if unk:
            relax.append("가격 미확인 후보: " + ", ".join(e["name"] for e in unk) + " — 날짜 넣은 가격을 확인하면 판정 가능.")
    # 날짜 조회 대상: 탈락하지 않았고 예약 가능 미확인인 후보를 총점 순으로(충족률 미달 포함 —
    # 날짜 조회 때 평점·후기·옵션 정보가 함께 채워져 충족률이 오르기 때문)
    n_targets = int(cfg["evidence"].get("check_targets", 10))
    targets = sorted([e for e in evs if e["status"] in ("regular", "special") and not _available(e)],
                     key=lambda e: (-e["total"], _price(e)))[:n_targets] if req_av else []
    return {"picks": picks, "special": special_pick, "low_coverage": [e["id"] for e in low_cov],
            "unconfirmed": [e["id"] for e in unconfirmed], "check_targets": [e["id"] for e in targets],
            "cross_bed": cross, "relax": relax, "ranked": [e["id"] for e in ok]}


def _cov(x: float) -> str:
    """충족률 표시: 60% 기준 판정과 어긋나지 않게 소수점 아래를 버린다(59.7 → 59)."""
    return str(int(math.floor(x)))


def _available(e: dict) -> bool:
    return ((e.get("availability") or {}).get("status")) == "available"


def _price(e: dict) -> int:
    c = e.get("chosen")
    return c["price"]["per_night_krw"] if c and c.get("price") else 10**12


# --------------------------------------------------------------------------- 데이터 읽기
def load_candidates(data_dir: Path, seg_id: str, allow_examples: bool) -> list[dict]:
    d = data_dir / seg_id
    out = []
    if not d.exists():
        return out
    for p in sorted(d.glob("*.json")):
        if p.name.startswith("_"):
            continue  # _longlist.json 등 보조 파일
        c = apply_manual(json.loads(p.read_text(encoding="utf-8")))
        if c.get("is_example") and not allow_examples:
            raise SystemExit(f"예시 데이터가 실제 데이터 폴더에 섞여 있습니다: {p}")
        c.setdefault("id", p.stem)
        c["_file"] = str(p)
        if c.get("segment") and c["segment"] != seg_id:
            raise SystemExit(f"{p}: segment={c['segment']} 인데 {seg_id} 폴더에 있습니다")
        if c.get("collect_only"):
            continue  # 후보 목록에만 있는 숙소(심층 조사 안 함)
        out.append(c)
    return out


def apply_manual(c: dict) -> dict:
    """사람이 확인한 값(manual 블록)을 자동 수집 값 위에 덮어쓴다."""
    man = c.get("manual") or {}
    for k, v in man.items():
        if k in ("facts", "mentions", "analyst") and isinstance(v, dict):
            c[k] = {**(c.get(k) or {}), **v}
        else:
            c[k] = v
    return c


def load_longlist(data_dir: Path, seg_id: str) -> list[dict]:
    p = data_dir / seg_id / "_longlist.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


# --------------------------------------------------------------------------- 보고서
def won(x: int | float | None) -> str:
    return "미확인" if x is None else f"{int(x):,}원"


def local(p: dict | None) -> str:
    if not p:
        return "미확인"
    return f"{p['total_local']:,.2f} {p['currency']}".replace(".00 ", " ")


BASIS_LABEL = {"dated": "날짜 확인", "neighbor_dated": "인접 날짜 확인(이 구간 날짜 아님)",
               "reference": "참고용(날짜 미반영)", "unknown": "미확인"}
REF_TAG = {"dated": "", "neighbor_dated": "(인접 날짜 가격 기준)"}


def render_report(cfg: dict, results: dict, segs: list[dict]) -> str:
    L = []
    L.append(f"# {cfg['title']}")
    L.append("")
    L.append(f"- 생성: {results['generated_at']} · 인원: {cfg['travelers']['description']}")
    fx = cfg["fx"]
    rates = ", ".join(f"1 {k} = {v:,}원" for k, v in fx["to_krw"].items() if k != "KRW")
    L.append(f"- 환율({fx['checked_at']}): {rates} — {fx['source'].strip()}")
    L.append(f"- 예산: 1박 {cfg['budget']['cap_per_night_krw']:,}원 이하(세금·수수료 포함), 특별 경험 예외 "
             f"{cfg['budget']['special_cap_per_night_krw']:,}원까지")
    L.append("- 가격 표시: **날짜 확인** = 해당 날짜·2인 조건으로 조회한 가격 / **참고용** = 날짜 미반영 최저가 등 / **미확인**")
    up = results.get("reference_uplift") or {}
    if up.get("n"):
        L.append(f"- 참고가 보정: 날짜 미지정 '최저가'는 실제 날짜 가격보다 낮게 나옵니다. 이 여행에서 두 가격이 모두 있는 "
                 f"{up['n']}곳의 비율(날짜 가격 ÷ 참고가) 중앙값 **{up['factor']:.2f}배**를 가격 점수에만 적용했습니다"
                 f"(비율 범위 {min(up['ratios']):.2f}~{max(up['ratios']):.2f}). 예산 탈락은 보정 전 가격으로만 판정합니다.")
    for n in results.get("notes", []):
        L.append(f"- {n}")
    L.append("")
    for seg in segs:
        sr = results["segments"][seg["id"]]
        evs = {e["id"]: e for e in sr["evaluations"]}
        L.append(f"## 구간 {seg['id']} — {seg['name']} ({seg['checkin']} → {seg['checkout']}, {sr['nights']}박)")
        L.append("")
        L.append(f"- 지역: {seg['area']} · 렌터카: {'있음' if seg.get('car') else '없음'} · 배점: {seg['profile']}")
        L.append(f"- 후보 수집 {sr['longlist_count']}곳 → 심층 평가 {len(sr['evaluations'])}곳 → "
                 f"탈락 {sum(1 for e in sr['evaluations'] if e['status']=='eliminated')}곳")
        for n in sr.get("notes", []):
            L.append(f"- {n}")
        L.append("")
        rk = sr["ranking"]
        final_ids = [p["id"] for p in rk["picks"]]
        if rk["special"]:
            final_ids.append(rk["special"]["id"])
        if rk["picks"]:
            L.append("### 추천")
            L.append("")
            L.append("| 순위 | 숙소 | 총점 | 1박(원) | 총액(원 / 현지) | 가격 근거 | 침대 | 트윈−더블 차액 | 주차 | 무료취소 | 근거 충족률 |")
            L.append("|---|---|---|---|---|---|---|---|---|---|---|")
            rows = [(f"{p['rank']}순위", evs[p["id"]]) for p in rk["picks"]]
            if rk["special"]:
                rows.append(("특별 경험", evs[rk["special"]["id"]]))
            for label, e in rows:
                L.append(_summary_row(label, e))
            L.append("")
            for p in rk["picks"]:
                L.append(f"- {p['rank']}순위 선정 이유: {p['why']}")
            if not rk["special"]:
                L.append("- 특별 경험 후보: 없음")
            else:
                sp = rk["special"]
                L.append(f"- 특별 경험 후보 추가 금액(1순위 대비, 숙박 총액): {won(sp['extra_vs_best_total_krw'])}")
            L.append("")
        else:
            L.append("### 추천: 기준을 통과한 숙소가 없습니다")
            L.append("")
        if len(rk["picks"]) < 2:
            L.append("**추천 2곳을 채우지 못했습니다.** 기준 미달 숙소로 채우지 않았습니다. 완화 방법:")
            for r in rk["relax"] or ["후보를 더 수집해야 합니다."]:
                L.append(f"- {r}")
            L.append("")
            lows = sorted((evs[i] for i in rk["low_coverage"]), key=lambda e: -e["total"])[:3]
            if lows:
                L.append("근거 충족률이 60%에 못 미쳐 추천에서 뺀 상위 후보(참고용 — 아래 '부족한 근거'를 확인하면 추천 대상이 될 수 있음):")
                L.append("")
                L.append("| 숙소 | 총점 | 1박(원) | 가격 근거 | 충족률 | 부족한 근거(배점 큰 순) | 날짜 가격 확인 |")
                L.append("|---|---|---|---|---|---|---|")
                for e in lows:
                    ch = e["chosen"]
                    L.append(f"| {_link(e)} | {e['total']:.1f} | {won(ch and ch['price'] and ch['price']['per_night_krw'])} | "
                             f"{BASIS_LABEL.get(ch['price']['basis'], '미확인') if ch and ch['price'] else '미확인'} | "
                             f"{_cov(e['coverage_pct'])}% | {_missing(e)} | "
                             + " · ".join(f"[{lab}]({u})" for lab, u in check_links(e, seg, cfg)) + " |")
                L.append("")
        unc = [evs[i] for i in rk.get("check_targets", [])]
        if unc:
            L.append("### 날짜 조회 대상 — 예약 가능 확인 전 잠정 순위")
            L.append("")
            L.append("이 날짜에 예약 가능한지 아직 확인하지 못한 후보를 총점 순으로 보여줍니다. "
                     "날짜를 넣어 예약 가능·가격·침대 문구를 확인하고(근거 충족률 60% 이상이면) 추천으로 올라갑니다. "
                     "충족률 미달 후보도 날짜 조회 때 평점·후기가 더 채워지므로 함께 조회합니다.")
            L.append("")
            L.append("| 잠정 | 숙소 | 총점 | 1박(원) | 가격 근거 | 침대 | 충족률 | 날짜 넣어 확인 |")
            L.append("|---|---|---|---|---|---|---|---|")
            for n, e in enumerate(unc, 1):
                ch = e["chosen"]
                tag = " (특별 경험)" if e["status"] == "special" else ""
                L.append(f"| {n} | {_link(e)}{tag} | {e['total']:.1f} | "
                         f"{won(ch and ch['price'] and ch['price']['per_night_krw'])} | "
                         f"{BASIS_LABEL.get(ch['price']['basis'], '미확인') if ch and ch['price'] else '미확인'} | "
                         f"{_bedlabel(e)} | {_cov(e['coverage_pct'])}%{' ⚠' if e['coverage_pct'] < cfg['evidence']['min_coverage_pct'] else ''} | "
                         + " · ".join(f"[{lab}]({u})" for lab, u in check_links(e, seg, cfg)) + " |")
            L.append("")
            if not rk["picks"]:
                regs = [e for e in unc if e["status"] != "special"][:2]
                sps = [e for e in unc if e["status"] == "special"][:1]
                final_ids += [e["id"] for e in regs + sps if e["id"] not in final_ids]
                L.append("아래는 잠정 1·2순위" + ("와 특별 경험 후보" if sps else "") + " 상세입니다(예약 가능 미확인).")
                L.append("")
        # 상세
        for fid in final_ids:
            e = evs[fid]
            L += _detail(e, seg, cfg)
        if rk["cross_bed"]:
            L.append("### 최종 후보 간 트윈−더블 차액(1박)")
            L.append("")
            L.append("| 트윈(숙소) | 더블(숙소) | 차액 | 규칙 |")
            L.append("|---|---|---|---|")
            for c in rk["cross_bed"]:
                L.append(f"| {evs[c['twin_of']]['name']} | {evs[c['double_of']]['name']} | {won(c['diff_per_night_krw'])} | {DECISION_LABEL[c['decision']]} |")
            L.append("")
        # 전체 순위표
        L.append("### 전체 평가표")
        L.append("")
        L.append("| 숙소 | 상태 | 총점 | 1박(원) | 가격 근거 | 침대 | 근거 충족률 | 탈락·경고 |")
        L.append("|---|---|---|---|---|---|---|---|")
        order = rk["ranked"] + [e["id"] for e in sr["evaluations"] if e["id"] not in rk["ranked"]]
        for i in order:
            e = evs[i]
            st = {"regular": "통과", "special": "특별 예외", "eliminated": "탈락"}[e["status"]]
            if e["status"] == "regular" and e["id"] in rk["low_coverage"]:
                st = "통과(근거 부족)"
            ch = e["chosen"]
            notes = "; ".join(e["eliminated_reasons"] + e["warnings"][:3])
            L.append(f"| {_link(e)} | {st} | {e['total']:.1f} | {won(ch and ch['price'] and ch['price']['per_night_krw'])} | "
                     f"{BASIS_LABEL.get(ch['price']['basis'], '미확인') if ch and ch['price'] else '미확인'} | "
                     f"{_bedlabel(e)} | {_cov(e['coverage_pct'])}% | {notes} |")
        L.append("")
        if sr["longlist"]:
            L.append(f"<details><summary>수집한 후보 {len(sr['longlist'])}곳 (심층 평가 전 목록)</summary>")
            L.append("")
            L.append("| 숙소 | 지역 | 평점(플랫폼, 후기 수) | 참고 가격 | 심층 평가 | 메모 |")
            L.append("|---|---|---|---|---|---|")
            for x in sr["longlist"]:
                cells = [x.get("name"), x.get("area", ""), x.get("rating", ""), x.get("ref_price", "미확인"),
                         "예" if x.get("deep") else "아니오", x.get("note", "")]
                L.append("| " + " | ".join(_cell(c) for c in cells) + " |")
            L.append("")
            L.append("</details>")
            L.append("")
    # 합계
    L.append("## 전체 숙박비 합계 (A~D)")
    L.append("")
    L.append("| 조합 | 총액 | 1인당 | 가격 근거 |")
    L.append("|---|---|---|---|")
    for key, label in (("first", "모두 1순위"), ("first_with_reference", "1순위 + 빈 구간 잠정 1위"),
                       ("second", "모두 2순위")):
        t = results["totals"].get(key)
        if not t:
            continue
        L.append(f"| {label} | {won(t['total_krw'])} | {won(t['per_person_krw'])} | {t['basis_note']} |")
    L.append("")
    return "\n".join(L)


def _cell(v) -> str:
    """표 칸 안의 '|'와 줄바꿈이 표를 깨지 않게 바꾼다."""
    return str(v if v is not None else "").replace("|", "·").replace("\n", " ")


def _missing(e: dict, top: int = 4) -> str:
    """근거가 없는 지표를 항목별로 묶어 배점 손실이 큰 순서로 보여준다."""
    loss = []
    for cat, c in e["categories"].items():
        n = len(c["indicators"])
        miss = [INDICATORS[k]["label"] for k, v in c["indicators"].items() if v["evidence"] < 1]
        if miss:
            lost = c["weight"] / n * sum(1 - v["evidence"] for v in c["indicators"].values())
            loss.append((lost, f"{CATEGORY_LABELS[cat]}: " + "·".join(miss)))
    return "; ".join(x for _, x in sorted(loss, key=lambda t: -t[0])[:top])


def check_links(e: dict, seg: dict, cfg: dict) -> list[tuple[str, str]]:
    """사용자가 직접 날짜 가격을 확인할 링크(브라우저에서 열기). 템플릿은 config.link_templates."""
    out = []
    hid = None
    m = re.search(r"detail-(\d+)", (e.get("links") or {}).get("trip") or "")
    if m:
        hid = m.group(1)
    vals = {"hotel_id": hid or "", "checkin": seg["checkin"], "checkout": seg["checkout"],
            "adults": cfg["travelers"]["adults"], "rooms": cfg["travelers"]["rooms"],
            "name": urllib.parse.quote_plus(e.get("name") or "")}
    for label, tpl in (cfg.get("link_templates") or {}).items():
        if "{hotel_id}" in tpl and not hid:
            continue
        out.append((label, tpl.format(**vals)))
    return out


def _link(e: dict) -> str:
    links = e.get("links") or {}
    url = links.get("trip") or links.get("booking") or links.get("official") or next(iter(links.values()), None)
    return f"[{e['name']}]({url})" if url else e["name"]


def _bedlabel(e: dict) -> str:
    ch = e.get("chosen")
    if not ch:
        tw = e["bed"]["twin"]
        return BED_CLASS_LABEL.get(tw["class"], "미확인") if tw else "미확인"
    lab = BED_CLASS_LABEL.get(ch["bed_class"], ch["bed_class"])
    return f"{lab}: {ch['bed_text']}" if ch.get("bed_text") else lab


def _summary_row(label: str, e: dict) -> str:
    ch = e["chosen"]
    p = ch["price"] if ch else None
    pk = e.get("parking")
    park = "해당 없음" if pk is None else {
        "free_onsite": "무료 자체", "near_cheap": "가깝고 저렴", "near_expensive": "가깝지만 비쌈",
        "near_fee_unknown": "인접 유료(요금 미확인)",
        "far_or_uncertain": "멀거나 불확실", "none": "없음"}.get(pk.get("type"), "미확인")
    if pk is None:
        pk = {}
    if pk.get("fee_krw_per_night") is not None:
        park += f" {won(pk['fee_krw_per_night'])}/박"
    diff = e["bed"]["diff_per_night_krw"]
    diff_s = (f"{won(diff)} → {DECISION_LABEL[e['bed']['decision']]}" if diff is not None
              else DECISION_LABEL[e["bed"]["decision"]])
    cancel = ch["cancel_free_until"] if ch and ch.get("cancel_free_until") else (ch.get("cancel_text") if ch and ch.get("cancel_text") else "미확인")
    return (f"| {label} | {_link(e)} | **{e['total']:.1f}** | {won(p and p['per_night_krw'])} | "
            f"{won(p and p['total_krw'])} / {local(p)} | {BASIS_LABEL.get(p['basis'], '미확인') if p else '미확인'} | "
            f"{_bedlabel(e)} | {diff_s} | {park} | {cancel} | {_cov(e['coverage_pct'])}% |")


def _detail(e: dict, seg: dict, cfg: dict) -> list[str]:
    L = [f"### {e['name']}", ""]
    r = e["rating"]
    if r:
        L.append(f"- 평점: 원점수 {r['raw10']:.2f}/10 → 베이지안 보정 {r['adj10']:.2f}/10 "
                 f"(후기 {r['count']:,}건, {', '.join(r['platforms'])})")
    for x in e.get("ratings_cross_check") or []:
        L.append(f"- 다른 플랫폼 교차 확인(점수 계산 미반영): {x.get('platform')} {x.get('score')}/{x.get('scale', 10)}"
                 + (f" (후기 {x['count']:,}건)" if x.get("count") else " (후기 수 미확인)")
                 + f" — {x.get('note', '')} {x.get('url', '')}".rstrip())
    if e.get("review_sample"):
        rs = e["review_sample"]
        L.append(f"- 읽은 후기: {rs.get('count_read', '?')}건 ({rs.get('period', '기간 미기재')}), 겨울 후기 {rs.get('winter_count', 0)}건"
                 + (f" — {rs['note']}" if rs.get("note") else ""))
    L.append("")
    L.append("| 항목 | 점수/배점 | 세부 근거 |")
    L.append("|---|---|---|")
    for cat, c in e["categories"].items():
        det = "; ".join(f"{INDICATORS[k]['label']} {v['score']:.1f} ({v['why']})" for k, v in c["indicators"].items())
        L.append(f"| {CATEGORY_LABELS[cat]} | {c['points']:.1f}/{c['weight']} | {det} |")
    L.append(f"| **합계** | **{e['total']:.1f}/100** | 근거 충족률 {_cov(e['coverage_pct'])}% |")
    L.append("")
    if e.get("room_types"):
        tw = [f"{r['name']}({r['bed_text']})" for r in e["room_types"] if r["class"] == "two_beds"]
        L.append("- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): "
                 + (f"침대 2개 객실 {len(tw)}종 — " + "; ".join(tw[:4]) if tw else "침대 2개 객실 안 보임"))
    bt, bd = e["bed"]["twin"], e["bed"]["double"]
    if bt or bd:
        L.append("- 침대 옵션(예약 옵션의 침대 문구 기준):")
        if bt:
            L.append(f"  - 침대 2개 쪽: {bt['name']} — \"{bt['bed_text']}\" ({BED_CLASS_LABEL[bt['class']]}) "
                     f"1박 {won(bt['price'] and bt['price']['per_night_krw'])}")
        if bd:
            L.append(f"  - 침대 1개 쪽: {bd['name']} — \"{bd['bed_text']}\" 1박 {won(bd['price'] and bd['price']['per_night_krw'])}")
        L.append(f"  - 판정: {DECISION_LABEL[e['bed']['decision']]}")
    for title, key in (("장점", "pros"), ("단점", "cons"), ("예약 전 확인할 것", "check_before_booking")):
        if e.get(key):
            L.append(f"- **{title}**")
            for x in e[key]:
                L.append(f"  - {x}")
    if e.get("segment_checks"):
        L.append("- **구간별 추가 확인**")
        for k, v in e["segment_checks"].items():
            L.append(f"  - {k}: {v}")
    if e.get("view_note"):
        L.append(f"- 뷰(점수 미반영, 참고): {e['view_note']}")
    if e.get("special"):
        sp = e["special"]
        L.append(f"- **특별 경험**: {cfg['budget']['special_allowed_types'].get(sp['type'], sp['type'])} — {sp.get('description', '')}")
        for ev in sp.get("evidence", []):
            L.append(f"  - 근거: {ev}")
        if sp.get("what_you_get_extra"):
            L.append(f"  - 추가 금액으로 얻는 것: {sp['what_you_get_extra']}")
    if e["warnings"]:
        L.append("- 경고: " + "; ".join(e["warnings"]))
    cl = check_links(e, seg, cfg)
    if cl:
        L.append("- 날짜 넣어 직접 확인할 링크: " + " · ".join(f"[{lab}]({u})" for lab, u in cl))
    inq = inquiry_text(e, seg)
    if inq:
        L.append("")
        L.append("<details><summary>숙소에 보낼 영어 문의문</summary>")
        L.append("")
        L.append("```")
        L.append(inq)
        L.append("```")
        L.append("")
        L.append("</details>")
    L.append("")
    return L


# --------------------------------------------------------------------------- 실행
def reference_uplift(cfg: dict, data_dir: Path, fx: FX, allow_examples: bool = False) -> dict:
    """참고가(날짜 미지정 '최저가')가 실제 날짜 가격보다 얼마나 낮은지, 같은 여행 데이터에서 계산한다.
    같은 숙소에 날짜 가격(dated)과 참고가가 모두 있으면 비율 = 날짜 가격(트윈 우선, 없으면 최저) ÷ 참고가.
    중앙값을 참고가 보정 배수로 쓴다(가격 점수에만 사용, 예산 탈락 판정에는 쓰지 않음)."""
    rp = cfg.get("reference_price") or {}
    mode = rp.get("uplift", "auto")
    if mode not in (None, "auto"):
        return {"factor": float(mode), "n": None, "ratios": [], "source": "config 고정값"}
    ratios, seen = [], set()
    for seg in cfg["segments"]:
        nights = (dt.date.fromisoformat(seg["checkout"]) - dt.date.fromisoformat(seg["checkin"])).days
        for c in load_candidates(data_dir, seg["id"], allow_examples):
            key = (c.get("links") or {}).get("trip") or c.get("name")
            if key in seen:
                continue
            opts = analyse_options(c, nights, fx)
            dated = [o for o in opts if o["price"] and o["price"]["basis"] == "dated"]
            ref = [o for o in opts if o["price"] and o["price"]["basis"] == "reference"]
            if not dated or not ref:
                continue
            tw = [o for o in dated if o["bed"]["class"] == "two_beds"]
            d = min(o["price"]["per_night_krw"] for o in (tw or dated))
            r = min(o["price"]["per_night_krw"] for o in ref)
            if r > 0:
                ratios.append(round(d / r, 3))
                seen.add(key)
    min_n = int(rp.get("min_pairs", 3))
    if len(ratios) < min_n:
        return {"factor": float(rp.get("fallback", 1.0)), "n": len(ratios), "ratios": ratios,
                "source": f"짝 {len(ratios)}개 < {min_n} → 기본값"}
    srt = sorted(ratios)
    k = len(srt)
    med = srt[k // 2] if k % 2 else (srt[k // 2 - 1] + srt[k // 2]) / 2
    return {"factor": round(med, 3), "n": k, "ratios": srt, "source": "같은 여행의 날짜 가격 ÷ 참고가 중앙값"}


def _note_lines(items) -> list[str]:
    """_notes.yaml 항목을 문장 목록으로. '제목: 내용' 줄은 YAML이 dict로 읽으므로 다시 문장으로 붙인다."""
    out = []
    for it in items or []:
        if isinstance(it, dict):
            out.extend(f"{k}: {v}" for k, v in it.items())
        elif it is not None:
            out.append(str(it).strip())
    return out


def run(cfg: dict, data_dir: Path, out_dir: Path | None, only: str | None = None,
        allow_examples: bool = False, now: str | None = None) -> dict:
    fx = FX(cfg)
    segs = [s for s in cfg["segments"] if not only or s["id"] == only]
    notes_path = data_dir / "_notes.yaml"
    notes = yaml.safe_load(notes_path.read_text(encoding="utf-8")) if notes_path.exists() else {}
    notes = notes or {}
    notes["trip"] = _note_lines(notes.get("trip"))
    notes["segments"] = {k: _note_lines(v) for k, v in (notes.get("segments") or {}).items()}
    uplift = reference_uplift(cfg, data_dir, fx, allow_examples)
    cfg = dict(cfg, _uplift=uplift)
    results = {"generated_at": now or dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "segments": {},
               "notes": (notes or {}).get("trip", []), "reference_uplift": uplift}
    for seg in segs:
        cands = load_candidates(data_dir, seg["id"], allow_examples)
        prior = segment_prior(cands, cfg)
        evs = [evaluate(c, seg, cfg, fx, prior) for c in cands]
        ranking = rank_segment(evs, seg, cfg)
        longlist = load_longlist(data_dir, seg["id"])
        by_name = {c["name"]: c for c in cands}
        for x in longlist:  # 심층 평가한 후보의 빈 지역 칸은 후보 파일 값으로 채운다
            c = by_name.get(x.get("name"))
            if c and not x.get("area"):
                x["area"] = (c.get("manual") or {}).get("area") or c.get("area") or ""
        results["segments"][seg["id"]] = {
            "nights": (dt.date.fromisoformat(seg["checkout"]) - dt.date.fromisoformat(seg["checkin"])).days,
            "prior10": round(prior, 3),
            "evaluations": evs,
            "ranking": ranking,
            "longlist": longlist,
            "longlist_count": max(len(longlist), len(cands)),
            "notes": ((notes or {}).get("segments") or {}).get(seg["id"], []),
        }
    results["totals"] = trip_totals(results, cfg)
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
        (out_dir / "report.md").write_text(render_report(cfg, results, segs), encoding="utf-8")
    return results


def trip_totals(results: dict, cfg: dict) -> dict:
    out = {}
    adults = cfg["travelers"]["adults"]
    for key, rank in (("first", 1), ("second", 2)):
        tot, missing, bases = 0, [], set()
        for sid, sr in results["segments"].items():
            pick = next((p for p in sr["ranking"]["picks"] if p["rank"] == rank), None)
            if rank == 2 and not pick:
                pick = next((p for p in sr["ranking"]["picks"] if p["rank"] == 1), None)
            e = pick and next(x for x in sr["evaluations"] if x["id"] == pick["id"])
            if not e or not e["chosen"] or not e["chosen"]["price"]:
                missing.append(sid)
                continue
            tot += e["chosen"]["price"]["total_krw"]
            bases.add(e["chosen"]["price"]["basis"])
        note = ", ".join(sorted(BASIS_LABEL.get(b, b) for b in bases)) or "-"
        if missing:
            note += f" · 미포함 구간: {', '.join(missing)}(추천 없음 또는 가격 미확인)"
        out[key] = {"total_krw": tot if not missing or tot else None,
                    "per_person_krw": krw_round(tot / adults) if tot else None, "basis_note": note}
        if key == "first" and missing:
            # 참고 행: 추천이 비어 있는 구간에 근거 충족률 미달 최고점 후보(가격 있는 곳)를 넣었을 때
            add, used = 0, []
            for sid in missing:
                sr = results["segments"][sid]
                evs = {x["id"]: x for x in sr["evaluations"]}
                pool = sr["ranking"].get("check_targets") or sr["ranking"]["low_coverage"]
                lows = sorted((evs[i] for i in pool
                               if evs[i]["chosen"] and evs[i]["chosen"]["price"] and evs[i]["status"] == "regular"),
                              key=lambda x: -x["total"])
                if lows:
                    add += lows[0]["chosen"]["price"]["total_krw"]
                    used.append(f"{sid}={lows[0]['name']}(잠정 1위, 충족률 {_cov(lows[0]['coverage_pct'])}%, "
                                f"{BASIS_LABEL.get(lows[0]['chosen']['price']['basis'])})")
            if used:
                t = tot + add
                out["first_with_reference"] = {
                    "total_krw": t, "per_person_krw": krw_round(t / adults),
                    "basis_note": "참고 — 추천 없는 구간에 잠정 1위(날짜 조회 전)를 넣은 값: " + "; ".join(used)}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="stay-evaluator 점수 계산")
    ap.add_argument("--config", default=str(SKILL_DIR / "config.yaml"))
    ap.add_argument("--data", help="후보 데이터 폴더(기본 data/<trip_id>)")
    ap.add_argument("--out", help="보고서 폴더(기본 reports/<trip_id>)")
    ap.add_argument("--segment", help="한 구간만 계산")
    ap.add_argument("--allow-examples", action="store_true", help="예시 데이터 허용(테스트 전용)")
    ap.add_argument("--check", action="store_true", help="데이터 형식만 검사")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    data_dir = Path(a.data) if a.data else SKILL_DIR / "data" / cfg["trip_id"]
    out_dir = Path(a.out) if a.out else SKILL_DIR / "reports" / cfg["trip_id"]
    res = run(cfg, data_dir, None if a.check else out_dir, a.segment, a.allow_examples)
    for sid, sr in res["segments"].items():
        picks = ", ".join(f"{p['rank']}순위 {p['id']}" for p in sr["ranking"]["picks"]) or "추천 없음"
        sp = sr["ranking"]["special"]["id"] if sr["ranking"]["special"] else "없음"
        print(f"[{sid}] 평가 {len(sr['evaluations'])}곳 · {picks} · 특별 경험 {sp}")
    if not a.check:
        print(f"보고서: {out_dir / 'report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
