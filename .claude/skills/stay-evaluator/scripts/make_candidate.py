#!/usr/bin/env python3
"""추출 JSON(extract_tripcom.py) + 후기 집계(mentions.py)로 후보 원자료(JSON) 뼈대를 만든다.

자동으로 채우는 것(근거가 페이지에 있는 것만):
  ratings, room_types(실물 객실 침대 구성), 참고용 최저가 옵션, mentions(자동 집계),
  late_checkin(프런트 24시간/체크인 마감), luggage_storage, elevator(있을 때만), private_bathroom,
  transit_walk_min(가장 가까운 역 안내 문구), key_spot_m(좌표 직선거리, config의 key_spot_coord),
  red_flags(자동 탐지 후보: 사람이 인용문을 확인해 고친다)
사람이 채우는 것: airport_min, parking 세부, 장단점, 구간별 확인, 날짜 가격, 특별 경험 근거.

이미 파일이 있으면 manual 블록(사람이 쓴 값)은 보존하고 자동 값만 갱신한다.

사용법: python3 -I scripts/make_candidate.py --segment A --extract EXTRACT.json [--asof 2026-12-04]
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mentions as mentions_mod  # noqa: E402
from score import classify_bed_text  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent


def slug(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:48] or "hotel"


def haversine_m(lat1, lng1, lat2, lng2) -> int:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return int(round(2 * r * math.asin(math.sqrt(a))))


def facility_names(ex: dict) -> set[str]:
    out = set()
    for items in (ex.get("facilities") or {}).values():
        for it in items:
            if it.get("icon") != "defect":
                out.add((it.get("name") or "").lower())
    out |= {(x or "").lower() for x in ex.get("popular_facilities", [])}
    return out


def parse_parking(ex: dict) -> dict | None:
    """Trip.com 주차 항목 → parking 사실. 확실한 것만 채우고 나머지는 비운다."""
    items = (ex.get("facilities") or {}).get("Parking") or []
    desc = " ".join(i["name"] for i in (ex.get("facilities") or {}).get("Parking (설명)", []))
    if not items:
        return None
    real = [i for i in items if i.get("icon") != "defect" and "charging" not in (i.get("name") or "").lower()]
    if not real:
        return {"type": None, "note": "Trip.com 시설 목록에 '주차' 미제공 표시(아이콘 defect) — 주변 공영주차 직접 확인 필요"}
    info = " | ".join(" ".join(i.get("info", [])) for i in real).lower() + " " + desc.lower()
    free = any((i.get("label") or "").lower() == "free" for i in real)
    paid = any("charge" in (i.get("label") or "").lower() for i in real)
    onsite = "on-site" in info or "onsite" in info
    offsite = "off-site" in info or "nearby" in info
    out = {"source": "Trip.com 시설 정보", "raw": desc or "; ".join(f"{i['name']}({i.get('label')})" for i in real)}
    if free and onsite:
        out.update({"type": "free_onsite", "walk_m": 0, "fee_krw_per_night": 0})
    elif free and offsite:
        out.update({"type": "far_or_uncertain", "fee_krw_per_night": 0})
    elif free:
        out.update({"type": "free_onsite", "fee_krw_per_night": 0,
                    "note": "무료 표시, 위치 문구 없음 — 자체 주차로 가정하지 않으려면 확인"})
    elif paid and onsite:
        out.update({"type": "near_fee_unknown", "walk_m": 0})
    elif paid:
        out.update({"type": "far_or_uncertain"})
    if "not required" in info or "reservation not needed" in info:
        out["reservation"] = "not_needed"
    elif "required" in info or "reservation needed" in info:
        out["reservation"] = "guaranteed_with_request"
    return out


def build(ex: dict, seg: dict, asof: dt.date, months: int = 12) -> dict:
    m = mentions_mod.count(ex, asof, months)
    fac = facility_names(ex)
    pol = ex.get("checkin_policy") or {}
    pol_text = " ".join(str(v) for v in pol.values()).lower()
    facts: dict = {}
    if "24/7" in pol_text or "24-hour front desk" in fac or "24-hour reception" in fac:
        facts["late_checkin"] = "24h"
    else:
        ci = str(pol.get("Check-in") or "")
        mm = re.search(r"[–-]\s*(\d{1,2}):(\d{2})", ci)
        if mm:
            end = int(mm.group(1))
            facts["late_checkin"] = "arranged" if (end >= 23 or end <= 3) else "limited"
    if "luggage storage" in fac:
        facts["luggage_storage"] = True
    if "elevator" in fac or "lift" in fac:
        facts["elevator"] = True
    elif any((it.get("name") or "").lower() == "elevator" and it.get("icon") == "defect"
             for items in (ex.get("facilities") or {}).values() for it in items):
        facts["elevator"] = False  # Trip.com이 '없음(defect)'으로 명시한 경우만
    twin_rooms = [r for r in ex.get("rooms", []) if classify_bed_text(r.get("bed"))["class"] == "two_beds"]
    if twin_rooms and all("Private bathroom" in (r.get("facilities") or []) for r in twin_rooms):
        facts["private_bathroom"] = True
    t = ex.get("traffic") or ""
    mt = re.search(r"approx\.\s*(\d+)\s*mins?\s*on foot", t)
    if mt and re.search(r"station|metro|tram|funicular|marmaray", t, re.I):
        facts["transit_walk_min"] = int(mt.group(1))
    park = parse_parking(ex)
    if park:
        facts["parking"] = park
    poi_rx = seg.get("key_spot_poi_regex")
    ks = seg.get("key_spot_coord")
    near = [int(p["walk_m"]) for p in ex.get("pois", []) if poi_rx and p.get("walk_m")
            and re.search(poi_rx, p.get("name") or "", re.I)]
    if near:
        facts["key_spot_m"] = min(near)
        facts["key_spot_basis"] = "Trip.com 주변 시설 도보 거리(가장 가까운 리프트·스키장 지점)"
    elif ks and ex.get("lat") is not None:
        facts["key_spot_m"] = haversine_m(ex["lat"], ex["lng"], ks[0], ks[1])
        facts["key_spot_basis"] = "좌표 직선거리(도로 거리는 더 길다)"

    r = ex["rating"]
    cats = {k: v for k, v in (r.get("categories") or {}).items() if v not in (None, 0)}
    opts = []
    pr = ex.get("price_reference")
    if pr:
        opts.append({"name": "Trip.com 표시 최저가(객실·날짜 미지정)", "bed_text": None,
                     "price": {"amount": pr["amount"], "currency": pr["currency"], "per": "night",
                               "basis": "reference", "taxes_included": None,
                               "checked_at": (ex.get("fetched_at") or "")[:10], "source": ex["url"],
                               "note": pr["text"]}})
    special_hint = [x for x in ("turkish bath (hammam)", "hammam", "sauna", "hot spring", "fireplace") if x in fac]
    return {
        "id": f"{seg['id']}-{slug(ex['name'])}",
        "segment": seg["id"],
        "name": ex["name"],
        "area": ex.get("zone"),
        "type": "hotel",
        "character": [ex.get("zone")] if ex.get("zone") else [],
        "address": ex.get("address"),
        "coord": [ex.get("lat"), ex.get("lng")],
        "links": {"trip": ex["url"]},
        "collected_at": asof.isoformat(),
        "availability": {"status": "unknown", "note": "날짜별 재고는 robots 허용 페이지에서 읽을 수 없음"},
        "ratings": [{"platform": "trip.com", "score": r["score"], "scale": 10, "count": r["count"],
                     "categories": cats, "positive_reviews": r.get("positive_reviews"),
                     "negative_reviews": r.get("negative_reviews"), "url": ex["url"],
                     "checked_at": (ex.get("fetched_at") or "")[:10]}],
        "room_types": [{"name": x["name"], "bed_text": x["bed"], "area": x.get("area"),
                        "window": x.get("window")} for x in ex.get("rooms", [])],
        "options": opts,
        "facts": facts,
        "mentions": m["mentions"],
        "red_flags": [{"type": f["type"], "recent_count": f["recent_count"], "auto": True,
                       "quotes": [h["quote"] for h in f["hits"][:3]]} for f in m["red_flag_candidates"]],
        "review_sample": {k: v for k, v in m["review_sample"].items() if k != "winter_negatives"} | {
            "platforms": ["trip.com"], "winter_negatives": m["review_sample"]["winter_negatives"]},
        "auto_notes": {"traffic": ex.get("traffic"), "checkin_policy": pol, "special_facility_hint": special_hint,
                       "pois": ex.get("pois", [])[:6], "ai_summary": ex.get("ai_summary"),
                       "parking_raw": (ex.get("facilities") or {}).get("Parking")},
    }


def merge(old: dict, new: dict) -> dict:
    """사람이 쓴 manual 블록을 보존한다(덮어쓰기는 score.py가 읽을 때 적용)."""
    out = copy.deepcopy(new)
    if old.get("manual"):
        out["manual"] = old["manual"]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--segment", required=True)
    ap.add_argument("--extract", required=True, nargs="+")
    ap.add_argument("--asof", default=dt.date.today().isoformat())
    ap.add_argument("--data")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load((SKILL_DIR / "config.yaml").read_text(encoding="utf-8"))
    seg = next(s for s in cfg["segments"] if s["id"] == a.segment)
    data = Path(a.data) if a.data else SKILL_DIR / "data" / cfg["trip_id"]
    (data / a.segment).mkdir(parents=True, exist_ok=True)
    for f in a.extract:
        ex = json.loads(Path(f).read_text(encoding="utf-8"))
        new = build(ex, seg, dt.date.fromisoformat(a.asof))
        p = data / a.segment / f"{new['id']}.json"
        if p.exists():
            new = merge(json.loads(p.read_text(encoding="utf-8")), new)
        p.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
