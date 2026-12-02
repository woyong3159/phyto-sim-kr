#!/usr/bin/env python3
"""Turn a raw transcript (SRT or VTT, incl. YouTube/CapCut/Vrew exports) into
reference-style vlog captions and, optionally, burn them into a video.

Reference style (measured from the analysed vlog):
  * one line only, bottom centre, small (~4% of frame height)
  * white sans-serif text on a semi-transparent black box (~65% opaque)
  * every spoken line is captioned; speakers are NOT colour-coded
  * situation notes written as "[...]" in the same box

Outputs <out>.srt (re-timed, re-chunked) and <out>.ass (styled).

usage: make_subtitles.py INPUT OUT_BASENAME [--max-chars 16] [--min-dur 0.8]
         [--font "Pretendard SemiBold"] [--size 44] [--box-opacity 0.65]
         [--margin 86] [--res 1920x1080] [--drop-fillers]
         [--burn VIDEO --burn-out OUT.mp4 [--fontsdir DIR]]
"""
import argparse
import html
import math
import re
import subprocess

TS = r"(?:\d+:)?\d\d:\d\d[.,]\d+"
FILLERS = {"음", "어", "엄", "흠", "으음", "어어", "음음"}


def ts(s):
    s = s.replace(",", ".")
    p = s.split(":")
    v = float(p[-1]) + int(p[-2]) * 60
    return v + int(p[0]) * 3600 if len(p) == 3 else v


def read_cues(path):
    """Return list of (start, end, text). Word-level YouTube VTT becomes word cues."""
    txt = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n")
    blocks = re.split(r"\n\n+", txt)
    cues, words = [], []
    wordlevel = "<c>" in txt
    for b in blocks:
        m = re.search(rf"({TS})\s*-->\s*({TS})", b)
        if not m:
            continue
        start, end = ts(m.group(1)), ts(m.group(2))
        body = [ln for ln in b[m.end():].split("\n")[1:]]
        if wordlevel:
            for ln in body:
                if "<c>" not in ln:
                    continue
                first = re.match(r"^([^<]*)", ln).group(1).strip()
                if first:
                    words.append([start, first])
                for t, w in re.findall(rf"<({TS})><c>([^<]*)</c>", ln):
                    words.append([ts(t), w.strip()])
        else:
            text = " ".join(re.sub(r"<[^>]+>", "", ln).strip() for ln in body if ln.strip())
            if text:
                cues.append((start, end, html.unescape(text)))
    if wordlevel:
        words = [(t, html.unescape(w).replace(">>", "").strip()) for t, w in words]
        words = [(t, w) for t, w in words if w and not re.fullmatch(r"\[[^\]]+\]", w)]
        for i, (t, w) in enumerate(words):
            nxt = words[i + 1][0] if i + 1 < len(words) else t + 0.6
            cues.append((t, min(nxt, t + 1.2), w))
    # drop exact duplicates (rolling captions)
    out, seen = [], set()
    for c in sorted(cues):
        key = (round(c[0], 2), c[2])
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out, wordlevel


def clen(s):
    return len(s.replace(" ", ""))


# Korean connective/final endings after which a caption break reads naturally.
GOOD_END = re.compile(r"([,.?!~]|는데|니까|어서|아서|면서|지만|거든|잖아|어요|아요|에요|예요|네요|죠|고|서|요|지|다)$")
NOT_ENDINGS = {"바다"}  # nouns that merely look like an ending


def good_break(word):
    return word not in NOT_ENDINGS and bool(GOOD_END.search(word))


def balanced_split(tokens, max_chars):
    """Split one utterance (list of (start, end, word)) into the fewest chunks that fit
    max_chars, choosing break points (dynamic programming) that keep chunk lengths even
    and prefer breaking after connective endings (~고, ~는데, ~요 ...)."""
    lens = [clen(t[2]) for t in tokens]
    total = sum(lens)
    n = max(1, math.ceil(total / max_chars))
    if n == 1 or len(tokens) == 1:
        return [tokens]
    target = total / n
    pre = [0]
    for L in lens:
        pre.append(pre[-1] + L)

    def cost(i, j):  # chunk = tokens[i:j]
        L = pre[j] - pre[i]
        c = (L - target) ** 2 / target
        if L > max_chars + 2:
            c += 100
        if j < len(tokens) and not good_break(tokens[j - 1][2]):
            c += 5
        return c

    INF = float("inf")
    best = [[INF] * (len(tokens) + 1) for _ in range(n + 1)]
    back = [[0] * (len(tokens) + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for k in range(1, n + 1):
        for j in range(1, len(tokens) + 1):
            for i in range(k - 1, j):
                if best[k - 1][i] < INF:
                    v = best[k - 1][i] + cost(i, j)
                    if v < best[k][j]:
                        best[k][j], back[k][j] = v, i
    cuts, j = [], len(tokens)
    for k in range(n, 0, -1):
        i = back[k][j]
        cuts.append(tokens[i:j])
        j = i
    return [c for c in reversed(cuts) if c]


def to_tokens(cues, wordlevel):
    """Word tokens with times. Cue-level input spreads words over the cue by length."""
    if wordlevel:
        return [[(s, e, w) for s, e, w in cues]], True
    utts = []
    for s, e, t in cues:
        words = t.split()
        total = sum(clen(w) for w in words) or 1
        pos, toks = s, []
        for w in words:
            d = (e - s) * clen(w) / total
            toks.append((pos, pos + d, w))
            pos += d
        utts.append(toks)
    return utts, False


def rebuild(cues, wordlevel, max_chars, min_dur, drop_fillers, gap_break=0.6):
    if drop_fillers:
        cues = [(s, e, " ".join(w for w in t.split() if w.strip(".,!?~") not in FILLERS)) for s, e, t in cues]
        cues = [c for c in cues if c[2].strip()]
    utts, split_on_pause = to_tokens(cues, wordlevel)
    if split_on_pause:  # word-level: an utterance ends at a pause or sentence-final punctuation
        words, utts, cur = utts[0], [], []
        for tok in words:
            if cur and (tok[0] - cur[-1][1] > gap_break or re.search(r"[.?!]$", cur[-1][2])):
                utts.append(cur)
                cur = []
            cur.append(tok)
        if cur:
            utts.append(cur)
    out = []
    for u in utts:
        for ch in balanced_split(u, max_chars):
            out.append([ch[0][0], ch[-1][1], " ".join(t[2] for t in ch)])
    # close tiny gaps (<0.3 s) so captions do not flicker
    for i in range(len(out) - 1):
        if 0 < out[i + 1][0] - out[i][1] < 0.3:
            out[i][1] = out[i + 1][0]
    # too-short captions: merge into the previous one if it still fits, else extend into the gap
    merged = []
    for c in out:
        if merged and c[1] - c[0] < min_dur and c[0] - merged[-1][1] < 0.3 \
                and clen(merged[-1][2] + c[2]) <= max_chars + 2:
            merged[-1][1], merged[-1][2] = c[1], merged[-1][2] + " " + c[2]
        else:
            merged.append(c)
    for i, c in enumerate(merged):
        nxt = merged[i + 1][0] if i + 1 < len(merged) else c[0] + 10
        if c[1] - c[0] < min_dur:
            c[1] = min(c[0] + min_dur, nxt)
        c[1] = min(c[1], nxt)
    return [c for c in merged if c[1] - c[0] > 0.2]


def fmt_srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_ass(t):
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(path, caps, a):
    w, h = (int(x) for x in a.res.lower().split("x"))
    scale = h / 1080
    alpha = round((1 - a.box_opacity) * 255)
    box = f"&H{alpha:02X}000000"
    size, margin, pad = round(a.size * scale), round(a.margin * scale), round(10 * scale)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Talk,{a.font},{size},&H00FFFFFF,&H00FFFFFF,{box},{box},0,0,0,0,100,100,0,0,3,{pad},0,2,40,40,{margin},1
Style: Situation,{a.font},{size},{a.situation_colour},&H00FFFFFF,{box},{box},0,0,0,0,100,100,0,0,3,{pad},0,2,40,40,{margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(head)
        for s, e, t in caps:
            style = "Situation" if t.startswith("[") else "Talk"
            t = t.replace("{", "(").replace("}", ")")
            f.write(f"Dialogue: 0,{fmt_ass(s)},{fmt_ass(e)},{style},,0,0,0,,{t}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("out")
    ap.add_argument("--max-chars", type=int, default=16, help="max characters per caption, spaces excluded")
    ap.add_argument("--min-dur", type=float, default=0.8)
    ap.add_argument("--font", default="Pretendard SemiBold")
    ap.add_argument("--size", type=int, default=44, help="font size at 1080p")
    ap.add_argument("--box-opacity", type=float, default=0.65)
    ap.add_argument("--margin", type=int, default=86, help="bottom margin at 1080p")
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--situation-colour", default="&H00FFFFFF", help="ASS colour for [..] notes")
    ap.add_argument("--drop-fillers", action="store_true")
    ap.add_argument("--burn")
    ap.add_argument("--burn-out")
    ap.add_argument("--fontsdir")
    a = ap.parse_args()

    cues, wordlevel = read_cues(a.input)
    caps = rebuild(cues, wordlevel, a.max_chars, a.min_dur, a.drop_fillers)
    with open(a.out + ".srt", "w", encoding="utf-8") as f:
        for i, (s, e, t) in enumerate(caps, 1):
            f.write(f"{i}\n{fmt_srt(s)} --> {fmt_srt(e)}\n{t}\n\n")
    write_ass(a.out + ".ass", caps, a)
    lens = [clen(t) for _, _, t in caps]
    print(f"{len(caps)} captions | avg {sum(lens) / max(1, len(lens)):.1f} chars | "
          f"longest {max(lens) if lens else 0} | files: {a.out}.srt, {a.out}.ass")
    if a.burn:
        out = a.burn_out or a.out + "_subbed.mp4"
        flt = f"ass={a.out}.ass" + (f":fontsdir={a.fontsdir}" if a.fontsdir else "")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.burn, "-vf", flt,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "copy", out], check=True)
        print("burned:", out)


if __name__ == "__main__":
    main()
