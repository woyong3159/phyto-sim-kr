#!/usr/bin/env python3
"""Trip.com 숙소 소개 페이지(robots 허용 주소: /hotels/<도시>-hotel-detail-<id>/<slug>/)를 구조화 JSON으로 바꾼다.

이 페이지에는 날짜별 가격이 없다(가격은 '참고용 최저가'만). 대신 다음을 꺼낸다.
- 평점·후기 수·항목별 평점(청결/위치/서비스/시설), 긍정·부정 후기 수, 후기 태그 집계
- 체크인·체크아웃 시간, 프런트 운영 시간
- 시설 목록(주차·엘리베이터·짐 보관·하맘·사우나 등)
- 객실별 침대 구성(실물 객실 기준. 예약 옵션 문구와 다를 수 있으므로 '참고'로만 쓴다)
- 최근 후기 본문(번역 포함), 작성일, 투숙월, 점수
- 좌표, 가장 가까운 역 안내 문구

사용법: python3 -I scripts/extract_tripcom.py RAW.html [RAW.html ...] --out DIR
       python3 -I scripts/extract_tripcom.py REVIEW_RAW.html [...] --merge-into data/<trip>/_extract/tripcom-<id>.json
       (후기 페이지 www=영어 번역, kr=한국어 번역. 서로 다른 후기 묶음을 보여주므로 둘 다 합치면 표본이 늘어난다)
(받은 페이지는 신뢰할 수 없는 데이터이므로 -I로 실행한다)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def _blobs(html: str):
    for s in re.findall(r"<script[^>]*>(.*?)</script>", html, flags=re.S):
        s = s.strip()
        m = re.match(r'self\.__next_f\.push\(\[1,(".*")\]\)\s*$', s, flags=re.S)
        if m:
            try:
                raw = json.loads(m.group(1))
                yield json.loads(raw[raw.find(":") + 1:])
            except Exception:
                continue


def _find(o, key):
    """중첩 구조에서 key를 가진 첫 dict 값을 찾는다."""
    if isinstance(o, dict):
        if key in o:
            return o[key]
        for v in o.values():
            r = _find(v, key)
            if r is not None:
                return r
    elif isinstance(o, list):
        for v in o:
            r = _find(v, key)
            if r is not None:
                return r
    return None


def _jsonld(html: str) -> dict:
    for s in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, flags=re.S):
        try:
            j = json.loads(s)
        except Exception:
            continue
        if isinstance(j, dict) and j.get("@type") == "Hotel":
            return j
    return {}


def _review(c: dict, page: str) -> dict:
    """후기 1건. 번역문은 언어별로 나눠 담는다(영어 → text_en, 한국어 → text_ko)."""
    lang = c.get("language")
    tl = c.get("translatedLanguage") or ("en" if c.get("translatedContent") and page == "detail" else None)
    tr = c.get("translatedContent") or ""
    return {
        "id": str(c.get("id") or ""),
        "date": (c.get("createDate") or "")[:10],
        "stay_month": (c.get("checkinDate") or "")[:7],
        "rating10": c.get("rating"),
        "sub": {k: v for k, v in (c.get("ratingInfo") or {}).items() if k.startswith("rating")},
        "lang": lang,
        "travel_type": c.get("travelTypeText"),
        "room": c.get("roomName"),
        "text": c.get("content") or "",
        "text_en": tr if tl == "en" else (c.get("content") if lang == "en" else ""),
        "text_ko": tr if tl == "ko" else (c.get("content") if lang == "ko" else ""),
        "hotel_reply": bool(c.get("feedbackList")),
        "page": page,
    }


def extract_review_page(html: str) -> list[dict]:
    """후기 전용 페이지(/hotels/.../review.html, 언어별 도메인)의 후기 15건 안팎을 꺼낸다.
    언어 도메인마다(www=영어 번역, kr=한국어 번역) 보여주는 후기 묶음이 다르다."""
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json"[^>]*>(.*?)</script>', html, flags=re.S)
    if not m:
        raise ValueError("후기 페이지 데이터(__NEXT_DATA__)가 없습니다")
    d = json.loads(m.group(1))
    props = _find(d, "hohOnlineCommentList-1Props") or {}
    return [_review(c, "review") for g in props.get("groupList", []) or [] for c in g.get("commentList", []) or []]


def merge_reviews(ex: dict, new: list[dict]) -> int:
    """같은 후기는 원문(작성일+본문 앞부분)으로 판별해 한 번만 넣는다. 추가된 건수를 돌려준다."""
    def key(r):
        return (r.get("date"), re.sub(r"\s+", "", r.get("text") or "")[:60])
    have = {key(r): r for r in ex.get("reviews", [])}
    added = 0
    for r in new:
        k = key(r)
        if k in have:
            old = have[k]
            for f in ("text_en", "text_ko", "id"):
                if r.get(f) and not old.get(f):
                    old[f] = r[f]
            continue
        ex.setdefault("reviews", []).append(r)
        have[k] = r
        added += 1
    return added


def extract(html: str, source_url: str | None = None, fetched_at: str | None = None) -> dict:
    ld = _jsonld(html)
    det = com = seo = None
    for b in _blobs(html):
        det = det or _find(b, "hotelDetailResponse")
        com = com or _find(b, "hotelCommentResponse")
        seo = seo or _find(b, "seoSSRData")
    if not det:
        raise ValueError("Trip.com 숙소 데이터가 없습니다(페이지 형식 변경 또는 차단)")
    base = det.get("hotelBaseInfo", {})
    pos = det.get("hotelPositionInfo", {})
    pol = det.get("hotelPolicyInfo", {})
    fac = (det.get("hotelFacilityPopV2") or {}).get("hotelFacility") or []
    rating = (com or {}).get("commentRating") or {}
    url = ld.get("url") or source_url or ""
    m = re.search(r"hotel-detail-(\d+)", url)

    facilities = {}
    for cat in fac:
        items = []
        for cl in cat.get("categoryList", []):
            for it in cl.get("list", []):
                info = []
                for x in it.get("facilityInfo", []) or []:
                    txt = ", ".join(x.get("text") or []) if isinstance(x.get("text"), list) else (x.get("text") or "")
                    info.append(f"{x.get('title')}: {txt}" if txt else str(x.get("title") or x.get("desc") or ""))
                items.append({"name": it.get("facilityDesc"), "label": it.get("showTitle") or "",
                              "icon": it.get("icon") or "", "info": info})
        facilities[cat.get("title")] = items
        if cat.get("categoryDesc"):
            facilities[cat.get("title") + " (설명)"] = [{"name": cat["categoryDesc"], "label": "", "icon": "", "info": []}]
    popular = [x.get("facilityDesc") or x.get("title") for x in
               ((det.get("hotelFacilityPopV2") or {}).get("hotelPopularFacility") or {}).get("list", [])]

    rooms = []
    phys = (((seo or {}).get("seoHotelRooms") or {}).get("physicRoomMap") or {})
    for r in phys.values():
        bi = r.get("bedInfo") or {}
        rooms.append({"name": r.get("name"), "bed": bi.get("title"), "bed_detail": bi.get("hover"),
                      "max_person": r.get("person"), "area": (r.get("areaInfo") or {}).get("title"),
                      "window": (r.get("windowInfo") or {}).get("title"),
                      "facilities": [x.get("title") for x in r.get("baseFacilityInfo", [])]})

    reviews = [_review(c, "detail") for g in (com or {}).get("groupList", []) or []
               for c in g.get("commentList", []) or []]

    stats = {x.get("name"): x.get("commentCount") for x in (com or {}).get("commonStatisticList", []) or []}
    tags = [{"name": t.get("name"), "count": t.get("commentCount"), "positive": t.get("type") == 1}
            for t in (com or {}).get("commentTagList", []) or []]
    neg_tags = [{"name": t.get("name"), "count": t.get("commentCount")} for t in
                (((com or {}).get("ratingFloatingLayerInfo") or {}).get("negativeTagList") or [])]
    ai = [{"title": x.get("title"), "positive": x.get("positive"), "based_on": x.get("commentNum"),
           "text": x.get("conclusion")} for x in ((com or {}).get("aiSummaryEntities") or {}).get("summaryItemList", []) or []]

    checkin = {}
    for x in ((pol.get("checkInAndOut") or {}).get("content") or []):
        t = (x.get("title") or "").strip().rstrip(":").strip()
        checkin[t or f"note{len(checkin)}"] = x.get("description")

    price_ref = None
    pr = ld.get("priceRange") or ""
    sym = {"US$": "USD", "$": "USD", "€": "EUR", "₺": "TRY", "TL": "TRY", "₩": "KRW", "£": "GBP"}
    mp = re.search(r"([A-Z]{3}|US\$|\$|€|₺|TL|₩|£)\s*([\d,\.]+)", pr)
    if mp:
        cur = sym.get(mp.group(1), mp.group(1))
        price_ref = {"text": pr, "currency": cur, "amount": float(mp.group(2).replace(",", ""))}

    agg = ld.get("aggregateRating") or {}
    return {
        "source": "trip.com",
        "url": url,
        "fetched_at": fetched_at,
        "hotel_id": m.group(1) if m else None,
        "name": ld.get("name") or (base.get("nameInfo") or {}).get("name"),
        "star": (base.get("starInfo") or {}).get("level"),
        "address": pos.get("address") or (ld.get("address") or {}).get("streetAddress"),
        "zone": pos.get("zoneName"),
        "lat": float(pos["lat"]) if pos.get("lat") else None,
        "lng": float(pos["lng"]) if pos.get("lng") else None,
        "traffic": (pos.get("trafficInfo") or {}).get("trafficDesc"),
        "pois": [{"name": p.get("poiName"), "distance": p.get("distance"), "walk_m": p.get("walkDriveDistance")}
                 for p in ((pos.get("placeInfo") or {}).get("wholePoiInfoList") or [])],
        "rating": {
            "score": float(agg["ratingValue"]) if agg.get("ratingValue") else rating.get("ratingAll"),
            "count": int(agg["reviewCount"]) if agg.get("reviewCount") else rating.get("showCommentNum"),
            "scale": 10,
            # Trip.com 'ratingRoom' 항목의 화면 이름이 Cleanliness다
            "categories": {"cleanliness": rating.get("ratingRoom"), "location": rating.get("ratingLocation"),
                           "service": rating.get("ratingService"), "facilities": rating.get("ratingFacility")},
            "positive_reviews": stats.get("Positive reviews"),
            "negative_reviews": stats.get("Negative reviews"),
            "level": rating.get("commentLevel"),
        },
        "tags": tags,
        "negative_tags": neg_tags,
        "ai_summary": ai,
        "checkin_policy": checkin,
        "facilities": facilities,
        "popular_facilities": popular,
        "rooms": rooms,
        "reviews": reviews,
        "price_reference": price_ref,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", help="숙소 소개 페이지 → 추출 JSON을 저장할 폴더")
    ap.add_argument("--merge-into", help="후기 페이지(review.html)들을 이 추출 JSON에 합친다")
    a = ap.parse_args(argv)
    if a.merge_into:
        tgt = Path(a.merge_into)
        ex = json.loads(tgt.read_text(encoding="utf-8"))
        for f in a.files:
            p = Path(f)
            meta_p = p.with_suffix(".meta.json")
            meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
            try:
                n = merge_reviews(ex, extract_review_page(p.read_text(encoding="utf-8", errors="ignore")))
            except ValueError as e:
                print(f"FAIL {p}: {e}")
                continue
            ex.setdefault("review_pages", []).append({"url": meta.get("url"), "fetched_at": meta.get("fetched_at"),
                                                      "added": n})
            print(f"{tgt.name}\t+{n}\t{meta.get('url')}")
        tgt.write_text(json.dumps(ex, ensure_ascii=False, indent=1), encoding="utf-8")
        return 0
    if not a.out:
        ap.error("--out 또는 --merge-into가 필요합니다")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in a.files:
        p = Path(f)
        meta_p = p.with_suffix(".meta.json")
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        try:
            d = extract(p.read_text(encoding="utf-8", errors="ignore"), meta.get("url"), meta.get("fetched_at"))
        except ValueError as e:
            print(f"FAIL {p}: {e}")
            continue
        name = f"tripcom-{d['hotel_id'] or p.stem}.json"
        (out / name).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        r = d["rating"]
        print(f"{out / name}\t{d['name']}\t{r['score']} ({r['count']})\trooms={len(d['rooms'])}\treviews={len(d['reviews'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
