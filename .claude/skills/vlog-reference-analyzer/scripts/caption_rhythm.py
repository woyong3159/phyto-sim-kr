#!/usr/bin/env python3
"""Measure the speech rhythm of a video from its captions (VTT or SRT).

Works best with YouTube auto-captions (word-level timing in <c> tags), and also
with ordinary VTT/SRT (cue-level timing; words are spread evenly over the cue).

Measures: speech coverage, pauses (likely b-roll / music moments), speech rate,
speaker changes (">>" markers), sound tags like [음악]/[웃음]/[Music]/[Laughter],
per-minute density, and (with --meta) which dialogue sits under the replay-heatmap peaks.

usage: caption_rhythm.py CAPTIONS [--meta meta.json] [--duration SEC] [--json out.json]
"""
import argparse
import html
import json
import re
import statistics as st

TS = r"(?:\d+:)?\d\d:\d\d[.,]\d+"


def ts(s):
    s = s.replace(",", ".")
    parts = s.split(":")
    sec = float(parts[-1]) + int(parts[-2]) * 60
    if len(parts) == 3:
        sec += int(parts[0]) * 3600
    return sec


def parse(path):
    txt = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n")
    # split on truly empty lines only: YouTube auto-captions contain lines holding a
    # single space inside a cue, which must not end the cue.
    blocks = re.split(r"\n\n+", txt)
    words, wordlevel = [], "<c>" in txt
    seen_cues = set()
    for b in blocks:
        m = re.search(rf"({TS})\s*-->\s*({TS})", b)
        if not m:
            continue
        start, end = ts(m.group(1)), ts(m.group(2))
        body = b[m.end():].split("\n")[1:]
        if wordlevel:
            for ln in body:
                if "<c>" not in ln:
                    continue
                first = re.match(r"^([^<]*)", ln).group(1).strip()
                if first:
                    words.append((start, first))
                for t, w in re.findall(rf"<({TS})><c>([^<]*)</c>", ln):
                    words.append((ts(t), w.strip()))
        else:
            text = " ".join(re.sub(r"<[^>]+>", "", ln).strip() for ln in body if ln.strip())
            if not text or (start, text) in seen_cues:
                continue
            seen_cues.add((start, text))
            toks = text.split()
            for i, w in enumerate(toks):
                words.append((start + (end - start) * i / max(1, len(toks)), w))
    words = [(t, html.unescape(w)) for t, w in words if w]
    words.sort(key=lambda x: x[0])
    return words, wordlevel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("captions")
    ap.add_argument("--meta")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--json")
    a = ap.parse_args()
    meta = json.load(open(a.meta, encoding="utf-8")) if a.meta else {}
    words, wordlevel = parse(a.captions)
    dur = a.duration or meta.get("duration") or (words[-1][0] + 2 if words else 0)
    tagre = re.compile(r"\[[^\]]+\]")
    tags = {}
    for t, w in words:
        for tag in tagre.findall(w):
            tags.setdefault(tag, []).append(round(t, 1))
    speaker_changes = sum(1 for _, w in words if w.startswith(">>"))
    # voice events: every token that is not a pure sound tag. A bare ">>" (speaker change
    # with no recognised words) is still evidence that someone is talking, so it counts
    # for pause measurement, but not as a word.
    events = [(t, tagre.sub("", w).strip()) for t, w in words]
    events = [(t, w) for t, w in events if w]
    real = [(t, w.replace(">>", "").strip()) for t, w in events]
    real = [(t, w) for t, w in real if w]
    gaps = [(events[i][0], events[i + 1][0] - events[i][0]) for i in range(len(events) - 1)]
    g = [x[1] for x in gaps]
    out = {"duration_s": dur, "word_level_timing": wordlevel, "words": len(real),
           "speaker_change_markers": speaker_changes,
           "speaker_changes_per_min": round(speaker_changes / (dur / 60), 1) if dur else None,
           "tags": {k: v for k, v in sorted(tags.items(), key=lambda x: -len(x[1]))}}
    if g:
        out["median_word_interval_s"] = round(st.median(g), 2)
        out["pause_table"] = []
        for thr in [1.5, 2, 3, 4, 6, 8, 12, 20]:
            sel = [x for x in gaps if x[1] >= thr]
            out["pause_table"].append({"min_pause_s": thr, "count": len(sel),
                                       "share_of_runtime_pct": round(100 * sum(x[1] for x in sel) / dur, 1)})
        out["speech_coverage_pct"] = round(100 - out["pause_table"][1]["share_of_runtime_pct"], 1)
        hang = sum(len(re.findall(r"[가-힣]", w)) for _, w in real)
        active = sum(x for x in g if x < 1.5)
        out["hangul_syllables_per_s"] = round(hang / active, 2) if active and hang else None
        out["words_per_s"] = round(len(real) / active, 2) if active else None

        def around(t0, t1):
            return " ".join(w for t, w in real if t0 <= t <= t1)

        out["long_pauses"] = [{"at": f"{int(t // 60):02d}:{int(t % 60):02d}", "pause_s": round(p, 1),
                               "before": around(t - 3, t)[-80:], "after": around(t + p, t + p + 3)[:80]}
                              for t, p in gaps if p >= 6]
    per_min = []
    for m in range(int(dur // 60) + 1):
        per_min.append({"min": m, "words": sum(1 for t, _ in real if m * 60 <= t < m * 60 + 60),
                        "tags": sum(1 for v in tags.values() for t in v if m * 60 <= t < m * 60 + 60),
                        "text": " ".join(w for t, w in real if m * 60 <= t < m * 60 + 60)[:160]})
    out["per_minute"] = per_min
    hm = meta.get("heatmap") or []
    if hm:
        out["heatmap_mean"] = round(sum(h["value"] for h in hm) / len(hm), 2)
        out["heatmap_peaks"] = [{"from": f"{int(h['start_time'] // 60):02d}:{int(h['start_time'] % 60):02d}",
                                 "value": round(h["value"], 2),
                                 "dialogue": " ".join(w for t, w in real if h["start_time"] <= t < h["end_time"])[:300]}
                                for h in sorted(hm, key=lambda x: -x["value"])[:8]]
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # human-readable summary
    print(f"duration {dur:.0f}s | words {out['words']} | word-level timing: {wordlevel}")
    for k in ["speech_coverage_pct", "median_word_interval_s", "hangul_syllables_per_s", "words_per_s",
              "speaker_changes_per_min", "heatmap_mean"]:
        if out.get(k) is not None:
            print(f"{k}: {out[k]}")
    for k, v in out["tags"].items():
        print(f"tag {k}: {len(v)}x at {[f'{int(t // 60)}:{int(t % 60):02d}' for t in v[:25]]}")
    for row in out.get("pause_table", []):
        print(f"pauses >= {row['min_pause_s']:>4}s: {row['count']:4d} ({row['share_of_runtime_pct']}% of runtime)")
    print("\nlong pauses (>=6s, likely b-roll/music):")
    for p in out.get("long_pauses", []):
        print(f"  {p['at']} +{p['pause_s']}s | {p['before'][-40:]} || {p['after'][:40]}")
    print("\nper minute (words | tags):")
    for r in per_min:
        print(f"  {r['min']:02d} {r['words']:4d} {'#' * (r['words'] // 5)} {'*' * r['tags']}")
    for p in out.get("heatmap_peaks", []):
        print(f"\nHEAT {p['from']} {p['value']}: {p['dialogue'][:200]}")


if __name__ == "__main__":
    main()
