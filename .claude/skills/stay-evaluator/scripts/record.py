#!/usr/bin/env python3
"""브라우저(크롬)로 날짜를 넣어 확인한 값을 후보 JSON의 manual 블록에 기록한다.

사람이 보는 화면에서 읽은 값만 넣는다(지어내지 않는다). 자동 수집 값은 건드리지 않는다.
윈도우에서는 python3 대신 python 또는 py 로 실행한다.

사용 예:
  # 예약 가능한 객실 옵션(세금·수수료 포함 총액) — 첫 날짜 옵션을 넣으면 참고가·인접 날짜 옵션은 지운다
  python3 scripts/record.py option --segment D --hotel "Nabu" --name "Standard Twin Room" \\
      --bed "2 single beds" --total 312000 --currency KRW --cancel-until 2026-12-29 \\
      --site Booking.com --source "https://..." [--breakfast yes] [--cave yes] [--taxes-included no --extra-local 20]
  # 그 날짜에 예약 불가(매진) 또는 휴업
  python3 scripts/record.py unavailable --segment D --hotel "Nabu" --status sold_out --site Booking.com --source URL
  # 다른 플랫폼 평점(점수 계산에 들어감)
  python3 scripts/record.py rating --segment C --hotel "Zümrüt" --platform booking.com --score 8.6 --count 412 \\
      --cat cleanliness=8.9 --cat location=9.1 --cat service=8.8 --source URL
  # 사실 값(점 표기로 하위 키)
  python3 scripts/record.py fact --segment B --hotel "Anatolian" --key parking.walk_m --value 50 --source "Booking.com 설명"
  # 후기 언급 수 직접 집계(읽은 후기에서 센 값)
  python3 scripts/record.py mention --segment C --hotel "Zümrüt" --indicator bath.heating --pos 4 --neg 1 \\
      --note "Booking.com 최근 후기 20건 중"
  # 목록에 없던 새 숙소
  python3 scripts/record.py new --segment D --name "Hotel X" --area Karakoy --coord 41.024,28.977 --url URL
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent


def load_cfg() -> dict:
    return yaml.safe_load((SKILL_DIR / "config.yaml").read_text(encoding="utf-8"))


def seg_dir(cfg: dict, seg: str, data: str | None) -> Path:
    base = Path(data) if data else SKILL_DIR / "data" / cfg["trip_id"]
    return base / seg


def find(cfg: dict, seg: str, hotel: str, data: str | None) -> Path:
    d = seg_dir(cfg, seg, data)
    hits = []
    for p in sorted(d.glob("*.json")):
        if p.name.startswith("_"):
            continue
        c = json.loads(p.read_text(encoding="utf-8"))
        if hotel == c.get("id") or hotel.lower() in (c.get("name") or "").lower():
            hits.append(p)
    if len(hits) != 1:
        names = ", ".join(p.stem for p in hits) or "없음"
        sys.exit(f"'{hotel}'에 맞는 후보가 1곳이 아님({names}). 이름을 더 길게 쓰거나 id를 쓰세요.")
    return hits[0]


def save(p: Path, c: dict) -> None:
    p.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"기록함: {p}")


def yesno(v: str | None) -> bool | None:
    if v is None:
        return None
    return v.lower() in ("y", "yes", "true", "1", "예", "네")


def today() -> str:
    return dt.date.today().isoformat()


def cmd_option(a, cfg) -> None:
    p = find(cfg, a.segment, a.hotel, a.data)
    c = json.loads(p.read_text(encoding="utf-8"))
    m = c.setdefault("manual", {})
    opts = [o for o in (m.get("options") or [])
            if ((o.get("price") or {}).get("basis") not in ("reference", "neighbor_dated"))]
    price = {"amount": a.total, "currency": a.currency.upper(), "per": a.per, "basis": "dated",
             "taxes_included": yesno(a.taxes_included), "checked_at": a.checked_at or today(),
             "source": a.source, "site": a.site}
    if a.extra_local:
        price["extra_local"] = a.extra_local
    o = {"name": a.name, "bed_text": a.bed, "price": price}
    if a.cancel_until:
        o["cancel_free_until"] = a.cancel_until
    if a.nonrefundable:
        o["cancel_text"] = "Non-refundable(환불 불가)"
    elif a.cancel_text:
        o["cancel_text"] = a.cancel_text
    if a.breakfast is not None:
        o["breakfast_included"] = yesno(a.breakfast)
    if a.cave is not None:
        o["cave"] = yesno(a.cave)
    if a.mandatory_fees_krw:
        o["mandatory_fees_krw"] = a.mandatory_fees_krw
    opts = [x for x in opts if not (x.get("name") == a.name and x.get("bed_text") == a.bed
                                    and (x.get("price") or {}).get("site") == a.site)]
    opts.append(o)
    m["options"] = opts
    m["availability"] = {"status": "available", "checked_at": a.checked_at or today(),
                         "note": f"{a.site} 날짜 조회에서 예약 가능 옵션 확인", "source": a.source}
    save(p, c)


def cmd_unavailable(a, cfg) -> None:
    p = find(cfg, a.segment, a.hotel, a.data)
    c = json.loads(p.read_text(encoding="utf-8"))
    m = c.setdefault("manual", {})
    if (m.get("availability") or {}).get("status") == "available" and not a.force:
        sys.exit("다른 사이트에서 예약 가능으로 기록돼 있습니다. 덮어쓰려면 --force")
    m["availability"] = {"status": a.status, "checked_at": a.checked_at or today(),
                         "note": a.note or f"{a.site} 날짜 조회 결과", "source": a.source}
    save(p, c)


def cmd_rating(a, cfg) -> None:
    p = find(cfg, a.segment, a.hotel, a.data)
    c = json.loads(p.read_text(encoding="utf-8"))
    m = c.setdefault("manual", {})
    base = m.get("ratings") or c.get("ratings") or []
    base = [r for r in base if (r.get("platform") or "").lower() != a.platform.lower()]
    cats = {}
    for kv in a.cat or []:
        k, v = kv.split("=", 1)
        cats[k.strip()] = float(v)
    base.append({"platform": a.platform, "score": a.score, "scale": a.scale, "count": a.count,
                 "categories": cats, "url": a.source, "checked_at": a.checked_at or today()})
    m["ratings"] = base
    save(p, c)


def _set_path(d: dict, dotted: str, value) -> None:
    keys = dotted.split(".")
    for k in keys[:-1]:
        d = d.setdefault(k, {})
    d[keys[-1]] = value


def cmd_fact(a, cfg) -> None:
    p = find(cfg, a.segment, a.hotel, a.data)
    c = json.loads(p.read_text(encoding="utf-8"))
    m = c.setdefault("manual", {})
    try:
        val = json.loads(a.value)
    except json.JSONDecodeError:
        val = a.value
    facts = m.setdefault("facts", {})
    top = a.key.split(".")[0]
    if top not in facts and isinstance((c.get("facts") or {}).get(top), dict):
        facts[top] = dict(c["facts"][top])  # 하위 키만 바꿀 때 자동 값을 먼저 복사
    _set_path(facts, a.key, val)
    if a.source:
        facts.setdefault("sources", {})[a.key] = a.source
    save(p, c)


def cmd_mention(a, cfg) -> None:
    p = find(cfg, a.segment, a.hotel, a.data)
    c = json.loads(p.read_text(encoding="utf-8"))
    m = c.setdefault("manual", {})
    m.setdefault("mentions", {})[a.indicator] = {"pos": a.pos, "neg": a.neg, "method": "manual-read",
                                                 "note": a.note}
    save(p, c)


def cmd_new(a, cfg) -> None:
    d = seg_dir(cfg, a.segment, a.data)
    d.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-")[:48] or "hotel"
    p = d / f"{a.segment}-{slug}.json"
    if p.exists():
        sys.exit(f"이미 있음: {p}")
    lat, lng = (float(x) for x in a.coord.split(",")) if a.coord else (None, None)
    c = {"id": f"{a.segment}-{slug}", "segment": a.segment, "name": a.name, "area": a.area, "type": "hotel",
         "character": [a.area] if a.area else [], "coord": [lat, lng], "links": {"site": a.url},
         "collected_at": today(), "availability": {"status": "unknown"}, "ratings": [], "room_types": [],
         "options": [], "facts": {}, "mentions": {}, "red_flags": [], "manual": {}}
    save(p, c)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="날짜 조회 결과 기록")
    ap.add_argument("--data", help="후보 데이터 폴더(기본 data/<trip_id>)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(sp, hotel=True):
        sp.add_argument("--segment", required=True)
        if hotel:
            sp.add_argument("--hotel", required=True, help="후보 id 또는 이름 일부")
        sp.add_argument("--source", help="확인한 페이지 주소")
        sp.add_argument("--checked-at", help="확인 날짜(기본 오늘)")

    o = sub.add_parser("option")
    common(o)
    o.add_argument("--name", required=True, help="예약 옵션의 객실 이름")
    o.add_argument("--bed", required=True, help="예약 옵션의 침대 문구 그대로")
    o.add_argument("--total", type=float, required=True, help="세금·수수료 포함 총액")
    o.add_argument("--currency", default="KRW")
    o.add_argument("--per", default="stay", choices=["stay", "night"])
    o.add_argument("--site", required=True)
    o.add_argument("--taxes-included", default="yes")
    o.add_argument("--extra-local", type=float, help="현장 지불 세금 등(같은 통화)")
    o.add_argument("--mandatory-fees-krw", type=float, help="필수 갈라 디너 등 원화")
    o.add_argument("--cancel-until", help="무료 취소 마감일 YYYY-MM-DD")
    o.add_argument("--nonrefundable", action="store_true")
    o.add_argument("--cancel-text")
    o.add_argument("--breakfast")
    o.add_argument("--cave", help="동굴 객실이면 yes")
    o.set_defaults(fn=cmd_option)

    u = sub.add_parser("unavailable")
    common(u)
    u.add_argument("--status", default="sold_out", choices=["sold_out", "closed"])
    u.add_argument("--site", default="")
    u.add_argument("--note")
    u.add_argument("--force", action="store_true")
    u.set_defaults(fn=cmd_unavailable)

    r = sub.add_parser("rating")
    common(r)
    r.add_argument("--platform", required=True)
    r.add_argument("--score", type=float, required=True)
    r.add_argument("--scale", type=float, default=10)
    r.add_argument("--count", type=int, required=True)
    r.add_argument("--cat", action="append", help="항목=점수 (cleanliness, location, service)")
    r.set_defaults(fn=cmd_rating)

    f = sub.add_parser("fact")
    common(f)
    f.add_argument("--key", required=True)
    f.add_argument("--value", required=True)
    f.set_defaults(fn=cmd_fact)

    mt = sub.add_parser("mention")
    common(mt)
    mt.add_argument("--indicator", required=True)
    mt.add_argument("--pos", type=int, required=True)
    mt.add_argument("--neg", type=int, required=True)
    mt.add_argument("--note", required=True, help="어디서 몇 건을 읽었는지")
    mt.set_defaults(fn=cmd_mention)

    n = sub.add_parser("new")
    common(n, hotel=False)
    n.add_argument("--name", required=True)
    n.add_argument("--area")
    n.add_argument("--coord", help="위도,경도")
    n.add_argument("--url", required=True)
    n.set_defaults(fn=cmd_new)

    a = ap.parse_args(argv)
    a.fn(a, load_cfg())
    return 0


if __name__ == "__main__":
    sys.exit(main())
