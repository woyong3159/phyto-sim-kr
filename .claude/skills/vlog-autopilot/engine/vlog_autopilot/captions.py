"""Caption building (reference style: one line, <=16 chars without spaces, natural Korean breaks)
and SRT export (the on-screen look is drawn by textlayer.py)."""
import math
import re

GOOD_END = re.compile(r"([,.?!~]|는데|니까|어서|아서|면서|지만|거든|잖아|어요|아요|에요|예요|네요|죠|고|서|요|지|다)$")
NOT_ENDINGS = {"바다"}
FILLERS = {"음", "어", "엄", "흠", "으음", "어어", "음음", "아"}


def clen(s):
    return len(s.replace(" ", ""))


def good_break(word):
    return word not in NOT_ENDINGS and bool(GOOD_END.search(word))


def balanced_split(tokens, max_chars):
    """tokens: [(start, end, word)]. Fewest chunks that fit, even lengths, natural breaks (DP)."""
    lens = [clen(t[2]) for t in tokens]
    total = sum(lens)
    n = max(1, math.ceil(total / max_chars))
    if n == 1 or len(tokens) == 1:
        return [tokens]
    target = total / n
    pre = [0]
    for L in lens:
        pre.append(pre[-1] + L)

    def cost(i, j):
        L = pre[j] - pre[i]
        c = (L - target) ** 2 / target
        if L > max_chars + 2:
            c += 100
        if j < len(tokens) and not good_break(tokens[j - 1][2]):
            c += 5
        return c

    INF = float("inf")
    N = len(tokens)
    best = [[INF] * (N + 1) for _ in range(n + 1)]
    back = [[0] * (N + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for k in range(1, n + 1):
        for j in range(1, N + 1):
            for i in range(k - 1, j):
                if best[k - 1][i] < INF:
                    v = best[k - 1][i] + cost(i, j)
                    if v < best[k][j]:
                        best[k][j], back[k][j] = v, i
    out, j = [], N
    for k in range(n, 0, -1):
        i = back[k][j]
        out.append(tokens[i:j])
        j = i
    return [c for c in reversed(out) if c]


def captions_from_words(words, t0, t1, max_chars=16, min_dur=0.8, gap_break=0.6, drop_fillers=True):
    """words: [[start, end, word, prob]] in clip time. Returns [[rel_start, rel_end, text]] relative to t0,
    only for words inside [t0, t1]."""
    toks = []
    for w in words:
        s, e, txt = float(w[0]), float(w[1]), str(w[2]).strip()
        if not txt or not (t0 <= (s + e) / 2 < t1):  # a word belongs to the piece holding its middle
            continue
        if drop_fillers and txt.strip(".,!?~") in FILLERS:
            continue
        toks.append((max(s, t0) - t0, min(e, t1) - t0, txt))
    if not toks:
        return []
    utts, cur = [], []
    for tok in toks:
        if cur and (tok[0] - cur[-1][1] > gap_break or re.search(r"[.?!]$", cur[-1][2])):
            utts.append(cur)
            cur = []
        cur.append(tok)
    if cur:
        utts.append(cur)
    caps = []
    for u in utts:
        for ch in balanced_split(u, max_chars):
            caps.append([ch[0][0], ch[-1][1], " ".join(t[2] for t in ch)])
    for i in range(len(caps) - 1):
        if 0 < caps[i + 1][0] - caps[i][1] < 0.3:
            caps[i][1] = caps[i + 1][0]
    merged = []
    for c in caps:
        if merged and c[1] - c[0] < min_dur and c[0] - merged[-1][1] < 0.3 and clen(merged[-1][2] + c[2]) <= max_chars + 2:
            merged[-1][1], merged[-1][2] = c[1], merged[-1][2] + " " + c[2]
        else:
            merged.append(c)
    end = t1 - t0
    for i, c in enumerate(merged):
        nxt = merged[i + 1][0] if i + 1 < len(merged) else end
        if c[1] - c[0] < min_dur:
            c[1] = min(c[0] + min_dur, nxt)
        c[1] = min(c[1], nxt, end)
    return [[round(c[0], 2), round(c[1], 2), c[2]] for c in merged if c[1] - c[0] > 0.2]


# ---------------- ASS ----------------
def write_srt(path, events):
    def ts(t):
        ms = int(round(max(0, t) * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    talk = [e for e in sorted(events, key=lambda x: x["start"]) if e["kind"] in ("talk", "note")]
    with open(path, "w", encoding="utf-8") as f:
        for i, e in enumerate(talk, 1):
            f.write(f"{i}\n{ts(e['start'])} --> {ts(e['end'])}\n{e['text']}\n\n")
