"""Automatic edit plan (the 'editor brain').

Turns media.json + analysis + music.json into _autopilot/plan.json and a readable
_autopilot/plan_summary.md. Claude reviews/edits plan.json (chapter names, title,
captions text, notes, cards, item order) before rendering; the renderer only follows the plan.

Structure (reference style):
  cold open (best 3 moments, <=10 s) -> title card -> chapters in shooting order
  each chapter: short scenery montage on music -> jump-cut conversation highlights
  climax chapter: extra 20-25 s montage; last chapter: outro montage -> fade out
"""
import datetime as dt
import math
from pathlib import Path

import numpy as np

from .captions import captions_from_words
from .util import fmt_tc, log, read_json, workdir, write_json

TIME_OF_DAY = [(5, "아침"), (11, "점심"), (14, "오후"), (18, "저녁"), (22, "밤")]


def _tod(h):
    name = "밤"
    for start, n in TIME_OF_DAY:
        if h >= start:
            name = n
    return name


def _km(a, b):
    if None in (a.get("lat"), a.get("lon"), b.get("lat"), b.get("lon")):
        return None
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def _t(s):
    return dt.datetime.fromisoformat(s)


def _trip_day(m):
    """Calendar day of the trip; a night out until 5 am still belongs to the day before."""
    return (_t(m["time"]) - dt.timedelta(hours=5)).date()


# ---------------- chapters ----------------
def make_chapters(media, st):
    items = [m for m in media if not m.get("live_photo")]
    chapters, cur, last_end, last = [], [], None, None
    for m in items:
        t = _t(m["time"])
        if cur:
            gap = (t - last_end).total_seconds() / 60
            km = _km(last, m)
            new_day = _trip_day(m) != _trip_day(cur[0]) and gap > 30
            if gap > st["chapter_gap_min"] or new_day or (km is not None and km > st["chapter_km"] and gap > 20):
                chapters.append(cur)
                cur = []
        cur.append(m)
        last_end = t + dt.timedelta(seconds=m.get("duration", 0) or 0)
        last = m
    if cur:
        chapters.append(cur)
    # merge chapters that are too thin to stand alone - but never across trip days
    def thin(ch):
        return (sum(m.get("duration", 0) for m in ch if m["kind"] == "video") < 45
                and sum(1 for m in ch if m["kind"] == "photo") < 4)

    merged, pending = [], None
    for ch in chapters:
        if pending is not None:
            if _trip_day(pending[0]) == _trip_day(ch[0]):
                ch = pending + ch
            else:
                merged.append(pending)
            pending = None
        if thin(ch):
            if merged and _trip_day(merged[-1][-1]) == _trip_day(ch[0]):
                merged[-1].extend(ch)
            else:
                pending = ch  # first of its day: join the next chapter of the same day
            continue
        merged.append(ch)
    if pending is not None:
        if merged and _trip_day(merged[-1][-1]) == _trip_day(pending[0]):
            merged[-1].extend(pending)
        else:
            merged.append(pending)
    day0 = _trip_day(merged[0][0]) if merged else None
    out = []
    for ch in merged:
        t0 = _t(ch[0]["time"])
        day = (_trip_day(ch[0]) - day0).days + 1
        out.append({"name": f"{day}일차 {_tod(t0.hour)}", "day": day, "media": ch})
    return out


# ---------------- talk units ----------------
def talk_units(an, st):
    units = []
    for a in an.values():
        segs = a.get("speech") or []
        lvl = np.array(a.get("level_db_10hz") or [-90.0])
        p50 = a.get("audio_db_p50") or -40
        groups, cur = [], []
        for s in segs:
            if cur and s["start"] - cur[-1]["end"] > st["group_gap"]:
                groups.append(cur)
                cur = []
            cur.append(s)
        if cur:
            groups.append(cur)
        for g in groups:
            words = [w for s in g for w in s["words"]]
            if not words:
                continue
            start, end = words[0][0], words[-1][1]
            dur = max(0.5, end - start)
            laugh = sum(s.get("laugh", 0) for s in g)
            excl = sum(s.get("exclaim", 0) for s in g)
            q = sum(s.get("question", 0) for s in g)
            seg_lvl = lvl[int(start * 10):int(end * 10) + 1]
            peak = float(seg_lvl.max() - p50) if len(seg_lvl) else 0.0
            conf = float(np.mean([s.get("logprob", -0.5) for s in g]))
            score = (0.6 * math.log1p(len(words)) + 1.6 * excl + 2.5 * laugh + 0.4 * q
                     + 0.08 * max(0.0, peak - 6) + 0.6 * min(conf + 1.0, 1.0))
            units.append({"mid": a["id"], "path": a["path"], "start": start, "end": end, "dur": dur,
                          "words": words, "score": round(score, 3), "value": score / (dur + 2.0),
                          "laugh": laugh, "excl": excl})
    return units


def pieces_of(unit, clip_dur, st):
    """Jump cuts: split the exchange wherever nobody talks for > jumpcut_pause."""
    ws = unit["words"]
    runs, cur = [], [ws[0]]
    for w in ws[1:]:
        if w[0] - cur[-1][1] > st["jumpcut_pause"]:
            runs.append(cur)
            cur = []
        cur.append(w)
    runs.append(cur)
    out = []
    for r in runs:
        a = max(0.0, r[0][0] - st["pad_before"])
        b = min(clip_dur, r[-1][1] + st["pad_after"])
        if out and a < out[-1][1] + 0.12:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [p for p in out if p[1] - p[0] >= st["min_piece"]]


def caps_for(words, a, b, st):
    """Captions for clip range [a, b] plus a confidence (mean word probability) per caption.
    Always built (they also go to the .srt); style 'captions': false only stops burning them in."""
    caps = captions_from_words(words, a, b, st["max_chars"])
    conf = []
    for cs, ce, _ in caps:
        ps = [w[3] for w in words if a + cs - 0.05 <= (w[0] + w[1]) / 2 <= a + ce + 0.05 and len(w) > 3]
        conf.append(round(float(np.mean(ps)), 2) if ps else 0.0)
    return caps, conf


# ---------------- b-roll ----------------
def broll_candidates(an, media_by_id, st):
    allsharp = [math.log1p(f["sharp"]) for a in an.values() for f in a.get("frames", [])]
    allcol = [f["colorful"] for a in an.values() for f in a.get("frames", [])]
    allmot = [f["motion"] for a in an.values() for f in a.get("frames", [])]
    if not allsharp:
        return []
    ms, ss = float(np.median(allsharp)), float(np.std(allsharp) + 1e-6)
    mc, sc = float(np.median(allcol)), float(np.std(allcol) + 1e-6)
    mot_hi = float(np.percentile(allmot, 80)) if allmot else 10
    cands = []
    for a in an.values():
        m = media_by_id[a["id"]]
        dur = a["duration"]
        busy = [(s["start"] - 0.4, s["end"] + 0.4) for s in a.get("speech", [])]
        last_t = -99
        for f in a.get("frames", []):
            t = f["t"]
            if t - last_t < 2.5:
                continue
            L = st["shot_max"]
            s0, s1 = max(0.2, t - L / 2), min(dur - 0.2, t + L / 2)
            if s1 - s0 < st["shot_min"] or any(s0 < b and s1 > a_ for a_, b in busy):
                continue
            q = (math.log1p(f["sharp"]) - ms) / ss + 0.5 * (f["colorful"] - mc) / sc
            if f["motion"] > mot_hi:
                q -= 0.8 * (f["motion"] - mot_hi) / (mot_hi + 1e-6)
            if not 45 <= f["bright"] <= 215:
                q -= 1.0
            if m["height"] > m["width"]:
                q -= 0.4  # vertical clips need a blurred fill, prefer landscape for montages
            cands.append({"kind": "clip", "mid": a["id"], "path": a["path"], "t": t, "in": s0, "out": s1,
                          "q": round(q, 3), "sig": np.array(f["sig"]), "time": m["time"]})
            last_t = t
    return cands


def photo_candidates(media, trip):
    from PIL import Image
    out = []
    for m in media:
        if m["kind"] != "photo":
            continue
        try:
            im = Image.open(Path(trip) / m["jpg"]).convert("L")
            im.thumbnail((320, 320))
            g = np.asarray(im, dtype=np.float32)
            lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
            hist = np.histogram(g, bins=16, range=(0, 256))[0]
            q = math.log1p(lap.var()) / 6 - (1.0 if not 45 <= g.mean() <= 215 else 0)
            sig = np.concatenate([hist / hist.sum(), np.zeros(16)])
        except Exception:
            continue
        out.append({"kind": "photo", "mid": m["id"], "path": m["jpg"], "q": round(q, 3), "sig": sig,
                    "time": m["time"], "portrait": m["height"] > m["width"]})
    return out


def _overlaps(used, c, margin=0.5):
    """used: {mid: [[a, b], ...]} footage already on screen. Photos are used once."""
    spans = used.get(c["mid"])
    if spans is None:
        return False
    if c["kind"] == "photo":
        return True
    return any(c["in"] < b + margin and c["out"] > a - margin for a, b in spans)


def mark_used(used, mid, a=None, b=None):
    used.setdefault(mid, [])
    if a is not None:
        used[mid].append([a, b])


def pick_shots(cands, n, used, lam=1.2, per_src=2):
    """Greedy: good-looking, visually different shots, at most `per_src` from one file,
    never re-using footage already on screen."""
    pool = [c for c in cands if not _overlaps(used, c)]
    chosen, count = [], {}
    while pool and len(chosen) < n:
        def val(c):
            if not chosen:
                return c["q"]
            sim = max(1 - 0.5 * float(np.abs(c["sig"] - o["sig"]).sum()) for o in chosen)
            return c["q"] - lam * sim - 0.6 * count.get(c["mid"], 0)
        best = max(pool, key=val)
        chosen.append(best)
        count[best["mid"]] = count.get(best["mid"], 0) + 1
        pool = [c for c in pool if c is not best and count.get(c["mid"], 0) < per_src
                and not (c["mid"] == best["mid"] and c["kind"] == "clip"
                         and c["in"] < best["out"] + 0.5 and c["out"] > best["in"] - 0.5)]
    return sorted(chosen, key=lambda c: (c["time"], c.get("t", 0)))


def spread(shots):
    """Chronological order, but avoid two shots of the same file back to back when possible."""
    out = list(shots)
    for i in range(1, len(out)):
        if out[i]["mid"] == out[i - 1]["mid"]:
            for j in range(i + 1, len(out)):
                if out[j]["mid"] != out[i - 1]["mid"] and (j + 1 >= len(out) or out[j + 1]["mid"] != out[i]["mid"]):
                    out[i], out[j] = out[j], out[i]
                    break
    return out


# ---------------- music ----------------
def assign_music(chapters, tracks, climax_idx):
    if not tracks:
        return {}, None
    by = {}
    for t in tracks:
        by.setdefault(t["mood"], []).append(t)
    use_count = {}

    def take(moods, avoid=None):
        for mood in moods:
            opts = [t for t in by.get(mood, []) if t["path"] != avoid]
            if opts:
                t = min(opts, key=lambda x: use_count.get(x["path"], 0))
                use_count[t["path"]] = use_count.get(t["path"], 0) + 1
                return t
        t = min([t for t in tracks if t["path"] != avoid] or tracks, key=lambda x: use_count.get(x["path"], 0))
        use_count[t["path"]] = use_count.get(t["path"], 0) + 1
        return t

    intro = take(["upbeat", "groove", "emotional", "chill"])
    res, prev = {}, intro["path"]
    for i, ch in enumerate(chapters):
        hour = _t(ch["media"][0]["time"]).hour
        if i == climax_idx:
            moods = ["emotional", "upbeat", "groove", "chill"]
        elif hour >= 19 or hour < 5:
            moods = ["chill", "groove", "emotional", "upbeat"]
        else:
            moods = ["groove", "upbeat", "chill", "emotional"] if i % 2 == 0 else ["upbeat", "groove", "chill", "emotional"]
        t = take(moods, avoid=prev)
        res[i] = t
        prev = t["path"]
    # outro: an emotional song, preferably one not used for the climax
    climax_path = res[climax_idx]["path"] if climax_idx is not None and climax_idx in res else None
    res["outro"] = take(["emotional", "chill", "upbeat", "groove"], avoid=climax_path or prev)
    return res, intro


def beat_durations(total, start_pos, track, st):
    """Shot lengths summing to ~total whose cuts land on beats of `track` (if any)."""
    if not track:
        n = max(1, round(total / ((st["shot_min"] + st["shot_max"]) / 2)))
        return [total / n] * n
    period = 60.0 / track["bpm"]
    k = max(1, round(((st["shot_min"] + st["shot_max"]) / 2) / period))
    shot = k * period
    while shot < st["shot_min"]:
        k += 1
        shot = k * period
    while shot > st["shot_max"] and k > 1:
        k -= 1
        shot = k * period
    pos = start_pos - track["beat_offset"]
    first = shot - (pos % period) if pos % period > 1e-3 else shot
    if first < st["shot_min"]:
        first += shot
    durs, acc = [first], first
    while acc + shot <= total + shot * 0.5:
        durs.append(shot)
        acc += shot
    return durs


# ---------------- main ----------------
def build_plan(trip, st):
    trip = Path(trip).resolve()
    w = workdir(trip)
    media_doc = read_json(w / "media.json")
    media = media_doc["media"]
    by_id = {m["id"]: m for m in media}
    an = {}
    for m in media:
        a = read_json(w / "analysis" / f"{m['id']}.json")
        if a:
            an[m["id"]] = a
    tracks = (read_json(w / "music.json", {}) or {}).get("tracks", [])
    raw_min = sum(m["duration"] for m in media if m["kind"] == "video" and not m.get("live_photo")) / 60
    target = st["target_minutes"] or min(st["max_minutes"], max(st["min_minutes"], raw_min * st["auto_ratio"]))
    target_s = target * 60

    chapters = make_chapters(media, st)
    units = talk_units(an, st)
    brolls = broll_candidates(an, by_id, st)
    photos = photo_candidates(media, trip)
    ch_of = {}
    for i, ch in enumerate(chapters):
        for m in ch["media"]:
            ch_of[m["id"]] = i
    for c in brolls + photos:
        c["ch"] = ch_of.get(c["mid"], 0)
    for u in units:
        u["ch"] = ch_of.get(u["mid"], 0)

    # climax: among the last ~45% of chapters, the one with the best scenery
    n = len(chapters)
    late = [i for i in range(n) if i >= int(n * 0.55)] or list(range(n))
    def scenery(i):
        qs = sorted([c["q"] for c in brolls + photos if c["ch"] == i], reverse=True)[:8]
        return sum(qs) if qs else -99
    climax = max(late, key=scenery) if n > 1 else None
    music_map, intro_track = assign_music(chapters, tracks, climax)

    # budget
    fixed = st["cold_open_max"] + st["title_dur"] + st["montage_first"] + st["montage_chapter"] * max(0, n - 1) \
        + (st["montage_climax"] if climax is not None else 0) + st["montage_outro"]
    talk_budget = max(target_s * 0.35, target_s - fixed)
    weight = []
    for i in range(n):
        sc = sum(u["score"] for u in units if u["ch"] == i)
        weight.append(sc ** 0.8 if sc > 0 else 0)
    wsum = sum(weight) or 1
    used_units = set()
    selected = {i: [] for i in range(n)}
    for i in range(n):
        budget = talk_budget * weight[i] / wsum
        cands = sorted([u for u in units if u["ch"] == i], key=lambda u: -u["value"])
        acc = 0.0
        for u in cands:
            ps = pieces_of(u, by_id[u["mid"]]["duration"], st)
            d = sum(b - a for a, b in ps)
            if not ps or acc + d > budget * 1.12:
                continue
            u["pieces"] = ps
            selected[i].append(u)
            used_units.add(id(u))
            acc += d
        selected[i].sort(key=lambda u: (by_id[u["mid"]]["time"], u["start"]))

    used_shots = {}  # mid -> [[in, out], ...] footage already on screen
    plan_chapters = []

    def talk_items(u):
        out = []
        for a, b in u["pieces"]:
            caps, conf = caps_for(u["words"], a, b, st)
            out.append({"type": "clip", "src": u["path"], "mid": u["mid"], "in": round(a, 2), "out": round(b, 2),
                        "role": "talk", "captions": caps, "caption_conf": conf})
        return out

    def montage(i, seconds, pos, track, pool_filter=None, per_src=2):
        pool = [c for c in brolls + photos if (pool_filter(c) if pool_filter else c["ch"] == i)]
        durs = beat_durations(seconds, pos, track, st)
        shots = pick_shots(pool, len(durs), used_shots, per_src=per_src)
        if len(shots) < len(durs) and per_src < 2:  # recap ran short: allow a 2nd shot per file
            tmp = {k: list(v) for k, v in used_shots.items()}
            for c in shots:
                mark_used(tmp, c["mid"], *((c["in"], c["out"]) if c["kind"] == "clip" else ()))
            shots += pick_shots(pool, len(durs) - len(shots), tmp, per_src=1)
        shots = spread(sorted(shots, key=lambda c: (c["time"], c.get("t", 0))))
        if len(shots) < len(durs) and shots:
            # thin pool: fewer, slightly longer shots instead of repeating footage
            per = min(st["shot_max"] + 1.0, seconds / len(shots))
            durs = [max(d, per) for d in durs[:len(shots)]]
        items = []
        for d, c in zip(durs, shots):
            if c["kind"] == "photo":
                mark_used(used_shots, c["mid"])
                items.append({"type": "photo", "src": c["path"], "mid": c["mid"], "dur": round(max(d, 2.0), 2),
                              "role": "montage", "motion": ["in", "out", "left", "right"][len(items) % 4]})
            else:
                mid_t = (c["in"] + c["out"]) / 2
                a = max(0.0, mid_t - d / 2)
                b = min(by_id[c["mid"]]["duration"] - 0.05, a + d)
                mark_used(used_shots, c["mid"], a, b)
                items.append({"type": "clip", "src": c["path"], "mid": c["mid"], "in": round(a, 2), "out": round(b, 2),
                              "role": "montage", "captions": []})
        return items

    def dur_of(it):
        return it["dur"] if it["type"] == "photo" else it["out"] - it["in"]

    # ----- intro: cold open + title -----
    intro_items = []
    best = sorted(units, key=lambda u: -(u["laugh"] * 3 + u["excl"] * 2 + u["score"]))[: st["cold_open_pieces"]]
    budget = st["cold_open_max"]
    for u in sorted(best, key=lambda u: by_id[u["mid"]]["time"]):
        ps = pieces_of(u, by_id[u["mid"]]["duration"], st)
        if not ps:
            continue
        a, b = max(ps, key=lambda p: p[1] - p[0])
        b = min(b, a + min(4.0, budget))
        if b - a < 1.0:
            continue
        caps, conf = caps_for(u["words"], a, b, st)
        intro_items.append({"type": "clip", "src": u["path"], "mid": u["mid"], "in": round(a, 2), "out": round(b, 2),
                            "role": "talk", "captions": caps, "caption_conf": conf})
        budget -= b - a
        if budget < 1.0:
            break
    title_bg = sorted([c for c in brolls if c["kind"] == "clip"] or photos, key=lambda c: -c["q"])[:1]
    if title_bg:
        c = title_bg[0]
        if c["kind"] == "clip":
            a = max(0.0, c["t"] - st["title_dur"] / 2)
            b = min(by_id[c["mid"]]["duration"] - 0.05, a + st["title_dur"])
            mark_used(used_shots, c["mid"], a, b)
            ti = {"type": "clip", "src": c["path"], "mid": c["mid"], "in": round(a, 2), "out": round(b, 2),
                  "role": "montage", "captions": []}
        else:
            mark_used(used_shots, c["mid"])
            ti = {"type": "photo", "src": c["path"], "mid": c["mid"], "dur": st["title_dur"], "role": "montage", "motion": "in"}
    else:
        ti = {"type": "color", "color": "black", "dur": st["title_dur"], "role": "montage"}
    first_t, last_t = _t(media[0]["time"]), _t(media[-1]["time"])
    date_txt = f"{first_t:%Y.%m.%d}" + (f" – {last_t:%m.%d}" if last_t.date() != first_t.date() else "")
    ti["title"] = {"text": media_doc.get("trip") or "우리들의 여행", "sub": date_txt}
    intro_items.append(ti)
    plan_chapters.append({"name": "인트로", "kind": "intro",
                          "music": {"path": intro_track["path"], "start": intro_track["beat_offset"]} if intro_track else None,
                          "items": intro_items})

    # ----- chapters -----
    for i, ch in enumerate(chapters):
        track = music_map.get(i)
        pos = 0.0
        items = []
        mlen = st["montage_first"] if i == 0 else st["montage_chapter"]
        mt = montage(i, mlen, pos, track)
        if mt:
            mt[0]["note"] = f"[{ch['name']}]"
        items += mt
        pos += sum(dur_of(x) for x in mt)
        talk = [it for u in selected[i] for it in talk_items(u)]
        if not mt and talk:
            talk[0]["note"] = f"[{ch['name']}]"
        if i == climax and talk:
            half = len(talk) // 2
            items += talk[:half]
            pos += sum(dur_of(x) for x in talk[:half])
            items += montage(i, st["montage_climax"], pos, track)
            pos = sum(dur_of(x) for x in items)
            items += talk[half:]
        else:
            items += talk
        plan_chapters.append({"name": ch["name"], "kind": "climax" if i == climax else "chapter",
                              "music": {"path": track["path"], "start": track["beat_offset"]} if track else None,
                              "items": items})
    # ----- outro: recap montage of the whole trip on its own (emotional) song -----
    otrack = music_map.get("outro")
    outro = montage(n - 1, st["montage_outro"], 0.0, otrack, pool_filter=lambda c: True, per_src=1)
    if outro:
        plan_chapters.append({"name": "아웃트로", "kind": "outro",
                              "music": {"path": otrack["path"], "start": otrack["beat_offset"]} if otrack else None,
                              "items": outro})

    total = sum(dur_of(it) for c in plan_chapters for it in c["items"])
    talk_total = sum(dur_of(it) for c in plan_chapters for it in c["items"] if it["role"] == "talk")
    plan = {
        "version": 1, "title": media_doc.get("trip") or "우리들의 여행", "date": date_txt,
        "target_minutes": round(target, 1), "planned_minutes": round(total / 60, 2),
        "talk_share": round(talk_total / total, 2) if total else 0,
        "chapters": plan_chapters, "end_card": {"text": media_doc.get("trip") or "", "sub": date_txt},
        "notes": ["Edit names/titles/captions freely; times are seconds in the source file."],
    }
    if (w / "plan.json").exists():  # keep earlier (possibly hand-edited) plans
        hist = w / "history"
        hist.mkdir(exist_ok=True)
        (w / "plan.json").replace(hist / f"plan_{dt.datetime.now():%Y%m%d_%H%M%S}.json")
    write_json(w / "plan.json", plan)
    write_summary(w / "plan_summary.md", plan, media_doc, an, tracks)
    log(f"plan: {total / 60:.1f} min (target {target:.1f}), talk {plan['talk_share'] * 100:.0f}%, "
        f"{len(plan_chapters)} chapters, climax={chapters[climax]['name'] if climax is not None else '-'}")
    return plan


def write_summary(path, plan, media_doc, an, tracks):
    L = [f"# 편집 계획: {plan['title']}  ({plan['date']})", "",
         f"- 원본: 영상 {media_doc['summary']['videos']}개 / {media_doc['summary']['raw_video_minutes']}분, "
         f"사진 {media_doc['summary']['photos']}장, 음악 {len(tracks)}곡",
         f"- 계획 길이: {plan['planned_minutes']}분 (목표 {plan['target_minutes']}분), 대화 비중 {plan['talk_share'] * 100:.0f}% (레퍼런스 약 60%)",
         f"- 촬영 시각 출처: {media_doc['summary']['time_sources']}", ""]
    warn = []
    if not tracks:
        warn.append("음악 파일이 없음 → BGM 없이 렌더링됨 (music 폴더에 mp3를 넣으면 자동 반영)")
    if media_doc["summary"].get("hdr_clips"):
        warn.append(f"HDR 영상 {media_doc['summary']['hdr_clips']}개 → SDR 변환 적용")
    logs = [a["path"] for a in an.values() if a.get("log_like")]
    if logs:
        warn.append(f"색이 아주 흐린(로그 촬영 의심) 영상 {len(logs)}개: {', '.join(logs[:5])}")
    if any(v for k, v in media_doc["summary"]["time_sources"].items() if k == "file_mtime"):
        warn.append("일부 파일은 촬영 시각을 몰라 파일 수정 시각으로 정렬함 → 순서 확인 필요")
    if media_doc["summary"].get("raw_360_skipped"):
        warn.append(f"360 원본 파일 {len(media_doc['summary']['raw_360_skipped'])}개는 건너뜀 → 카메라 앱에서 일반 mp4로 내보내 넣으면 사용됨")
    if not media_doc["summary"].get("videos"):
        warn.append("영상 파일이 하나도 없음 → 폴더를 확인")
    low = sum(1 for c in plan["chapters"] for it in c["items"] for v in (it.get("caption_conf") or []) if v < 0.5)
    if low:
        warn.append(f"음성인식이 불확실한 자막 {low}개(⚠ 표시) → 앞뒤 맥락으로 고치거나 지우기")
    if warn:
        L += ["## 확인할 점"] + [f"- {x}" for x in warn] + [""]
    t = 0.0
    for c in plan["chapters"]:
        d = sum(it["dur"] if it["type"] in ("photo", "color") else it["out"] - it["in"] for it in c["items"])
        L.append(f"## [{fmt_tc(t)}] {c['name']} ({d:.0f}초, {c['kind']}) 음악: {Path(c['music']['path']).name if c.get('music') else '없음'}")
        for it in c["items"]:
            d = it["dur"] if it["type"] in ("photo", "color") else it["out"] - it["in"]
            src = it.get("src", it.get("color", ""))
            extra = ""
            if it.get("title"):
                extra += f" TITLE「{it['title']['text']}」"
            if it.get("note"):
                extra += f" NOTE{it['note']}"
            cf = it.get("caption_conf") or []
            caps = " / ".join(("⚠" if k < len(cf) and cf[k] < 0.5 else "") + c_[2]
                              for k, c_ in enumerate(it.get("captions", [])))
            rng = f"{it['in']:.1f}-{it['out']:.1f}" if it["type"] == "clip" else ""
            L.append(f"- {fmt_tc(t)} {it['role']:<7} {Path(src).name} {rng} ({d:.1f}s){extra}" + (f" — {caps}" if caps else ""))
            t += d
        L.append("")
    Path(path).write_text("\n".join(L), encoding="utf-8")
