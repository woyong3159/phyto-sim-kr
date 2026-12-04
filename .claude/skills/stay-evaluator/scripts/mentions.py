#!/usr/bin/env python3
"""후기 본문에서 지표별 긍정·부정 언급 횟수를 센다(암산 금지 → 코드로 집계).

입력: extract_tripcom.py가 만든 JSON(또는 같은 형식의 reviews 목록을 가진 JSON)
출력: {"mentions": {지표: {pos, neg, quotes}}, "red_flag_candidates": [...], "review_sample": {...}}

규칙(references/mention_keywords.yaml):
- 기준일로부터 최근 N개월(기본 12) 후기만 센다. 겨울(12·1·2월 투숙) 후기는 따로 센다.
- 한 후기에서 같은 지표는 긍정 최대 1, 부정 최대 1로 센다(한 사람이 여러 번 세지지 않게).
- Trip.com 후기 태그(예: Comfortable bed 17건)는 tag_cap(기본 5)까지만 긍정으로 더한다(전체 기간 집계라서).
- 영어 번역문이 있으면 영어 키워드, 없고 한국어(원문·kr.trip.com 번역)가 있으면 한국어 키워드(ko 절)로 센다.
- 결과는 1차 자동 집계다. quotes(인용문)를 보고 틀린 것은 사람이 고치고 note에 이유를 적는다.

사용법: python3 -I scripts/mentions.py EXTRACT.json [--asof 2026-12-04] [--months 12]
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
KW = yaml.safe_load((SKILL_DIR / "references" / "mention_keywords.yaml").read_text(encoding="utf-8"))
WINTER = {12, 1, 2}


def _has(text: str, phrase: str) -> re.Match | None:
    return re.search(r"(?<![a-z])" + re.escape(phrase.lower()) + r"(?![a-z])", text)


def _any(text: str, phrases) -> str | None:
    for p in phrases or []:
        if _has(text, p):
            return p
    return None


def _negated(clause: str, cue: str) -> bool:
    m = _has(clause, cue)
    if not m:
        return False
    before = clause[:m.start()].split()[-3:]
    return any(any(str(n) in w for n in KW["negators"]) for w in before)


def clauses(text: str) -> list[str]:
    t = text.lower().replace("’", "'")
    parts = re.split(r"[.!?;\n]+|\bbut\b|\bhowever\b|\balthough\b|\bthough\b|\bexcept\b", t)
    return [p.strip() for p in parts if p and p.strip()]


def classify_clause(ind: str, spec: dict, clause: str) -> str | None:
    if spec.get("topic_neg") and _any(clause, spec["topic_neg"]):
        return "neg"
    if not _any(clause, spec.get("topic")):
        return None
    if spec.get("only_with") and not _any(clause, spec["only_with"]):
        return None
    neg_cues = spec.get("neg") or KW["common_neg"]
    pos_cues = spec.get("pos") or KW["common_pos"]
    n = _any(clause, neg_cues)
    p = _any(clause, pos_cues)
    if p and _negated(clause, p):
        return "neg"
    if n and _negated(clause, n):
        # "not noisy", "no problem" → 긍정
        return "pos"
    if n:
        return "neg"
    if p:
        return "pos"
    return None


# ------------------------------------------------------------------ 한국어 후기
KO = KW.get("ko") or {}


def _ko_hits(text: str, cue: str) -> list[int]:
    return [m.start() for m in re.finditer(re.escape(cue.lower()), text)]


def _ko_negated_at(text: str, pos: int, cue: str) -> bool:
    before = text[max(0, pos - 2):pos]
    after = text[pos + len(cue):pos + len(cue) + 5]
    if any(before.endswith(n) for n in KO.get("before_negators", [])):
        return True
    return any(n in after for n in KO.get("after_negators", []))


def _ko_find(text: str, cues) -> tuple[str, bool] | None:
    """(찾은 신호, 부정되었는지). 부정되지 않은 위치가 하나라도 있으면 그쪽을 쓴다."""
    found = None
    for c in cues or []:
        hits = _ko_hits(text, c)
        if not hits:
            continue
        neg = all(_ko_negated_at(text, h, c) for h in hits)
        if not neg:
            return c, False
        found = found or (c, True)
    return found


def ko_clauses(text: str) -> list[str]:
    t = text.lower()
    rx = r"[.!?;\n,~]+|" + "|".join(re.escape(x) for x in KO.get("clause_split", []))
    return [p.strip() for p in re.split(rx, t) if p and p.strip()]


def ko_classify_clause(spec: dict, clause: str) -> str | None:
    if spec.get("topic_neg") and _ko_find(clause, spec["topic_neg"]):
        hit = _ko_find(clause, spec["topic_neg"])
        return "pos" if hit[1] else "neg"
    if not any(_ko_hits(clause, t.lower()) for t in spec.get("topic") or []):
        return None
    if spec.get("only_with") and not any(_ko_hits(clause, t.lower()) for t in spec["only_with"]):
        return None
    n = _ko_find(clause, spec.get("neg") or KO.get("common_neg"))
    p = _ko_find(clause, spec.get("pos") or KO.get("common_pos"))
    if p and p[1]:
        return "neg"           # "깨끗하지 않", "불친절"
    if n and n[1]:
        return "pos"           # "소음이 없", "불편함 없이"
    if n:
        return "neg"
    if p:
        return "pos"
    return None


def review_text(r: dict) -> tuple[str, str]:
    """(본문, 언어) — 영어 번역 우선, 없으면 한국어(원문 또는 번역)."""
    if (r.get("text_en") or "").strip():
        return r["text_en"], "en"
    if (r.get("text_ko") or "").strip():
        return r["text_ko"], "ko"
    if r.get("lang") == "ko":
        return r.get("text") or "", "ko"
    return r.get("text") or "", "en"


def count(extract: dict, asof: dt.date, months: int = 12) -> dict:
    cutoff = asof - dt.timedelta(days=round(months * 30.44))
    inds = KW["indicators"]
    res = {k: {"pos": 0, "neg": 0, "pos_quotes": [], "neg_quotes": []} for k in inds}
    flags: dict[str, list] = {}
    used, winter, skipped_old, langs, read_as = 0, 0, 0, {}, {}
    winter_neg = []
    for r in extract.get("reviews", []):
        d = r.get("date")
        try:
            rd = dt.date.fromisoformat(d) if d else None
        except ValueError:
            rd = None
        if rd and rd < cutoff:
            skipped_old += 1
            continue
        text, tlang = review_text(r)
        if not text.strip():
            continue
        used += 1
        langs[r.get("lang")] = langs.get(r.get("lang"), 0) + 1
        read_as[tlang] = read_as.get(tlang, 0) + 1
        sm = r.get("stay_month") or ""
        is_winter = len(sm) >= 7 and int(sm[5:7]) in WINTER
        winter += is_winter
        cl = clauses(text) if tlang == "en" else ko_clauses(text)
        for ind, spec in inds.items():
            got = set()
            kspec = (KO.get("indicators") or {}).get(ind)
            if tlang == "ko" and not kspec:
                continue
            for c in cl:
                v = classify_clause(ind, spec, c) if tlang == "en" else ko_classify_clause(kspec, c)
                if v and v not in got:
                    got.add(v)
                    res[ind][v] += 1
                    q = f"[{d}{' 겨울' if is_winter else ''}] {c[:160]}"
                    res[ind][f"{v}_quotes"].append(q)
                    if is_winter and v == "neg" and ind in ("bath.heating", "bath.hot_water", "sleep.room_temp"):
                        winter_neg.append({"indicator": ind, "quote": q})
        low = text.lower()
        rf = KW["red_flags"] if tlang == "en" else (KO.get("red_flags") or {})
        for ftype, phrases in rf.items():
            if tlang == "en":
                # "no hidden fees", "never felt unsafe" 처럼 부정어가 앞에 붙은 것은 빼고 찾는다
                hit = next((x for x in phrases if _has(low, x) and not _negated(low, x)), None)
            else:
                hit = next((x for x in phrases if any(not _ko_negated_at(low, h, x) for h in _ko_hits(low, x))), None)
            if hit:
                flags.setdefault(ftype, []).append({"date": d, "phrase": hit, "quote": text[:240]})
    # 태그(전체 기간) 반영
    cap = int(KW.get("tag_cap", 5))
    tag_used = []
    for t in extract.get("tags", []) or []:
        for ind in KW["tag_map"].get(t.get("name"), []):
            add = min(cap, int(t.get("count") or 0))
            if add > 0:
                res[ind]["pos"] += add
                tag_used.append(f"{t['name']}({t.get('count')}건→{add})→{ind}")
    for t in extract.get("negative_tags", []) or []:
        tag_used.append(f"부정 태그: {t.get('name')}({t.get('count')})")
    mentions = {}
    for ind, v in res.items():
        if v["pos"] or v["neg"]:
            mentions[ind] = {"pos": v["pos"], "neg": v["neg"], "method": "auto-keyword",
                             "quotes": (v["neg_quotes"][:3] + v["pos_quotes"][:2])}
    return {
        "mentions": mentions,
        "red_flag_candidates": [{"type": k, "recent_count": len(v), "hits": v} for k, v in flags.items()],
        "review_sample": {"count_read": used, "winter_count": winter, "skipped_older": skipped_old,
                          "period": f"{cutoff.isoformat()} ~ {asof.isoformat()}", "languages": langs,
                          "read_as": read_as,
                          "winter_negatives": winter_neg, "tags_used": tag_used},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("extract")
    ap.add_argument("--asof", default=dt.date.today().isoformat())
    ap.add_argument("--months", type=int, default=12)
    a = ap.parse_args(argv)
    ex = json.loads(Path(a.extract).read_text(encoding="utf-8"))
    out = count(ex, dt.date.fromisoformat(a.asof), a.months)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
