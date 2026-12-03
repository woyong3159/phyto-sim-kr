"""Background-music analysis: tempo (BPM), beat grid, energy, mood.

Mood comes from the folder/file name if it says so (music/신나는/..., chill_xxx.mp3 ...),
otherwise from the audio: emotional (builds up), upbeat (fast), chill (soft), groove (rest).
Writes _autopilot/music.json.
"""
import re
from pathlib import Path

import numpy as np

from .util import decode_pcm, log, read_json, workdir, write_json

SR = 22050
NAME_MOODS = [
    ("upbeat", r"upbeat|신나|신남|흥|경쾌|밝은|happy|opening|오프닝|intro"),
    ("chill", r"chill|잔잔|lofi|lo-fi|calm|편안|night|밤|숙소"),
    ("emotional", r"emotional|감성|감동|ending|엔딩|outro|climax|클라이맥스|cinematic"),
    ("groove", r"groove|drive|드라이브|funk|citypop|city.?pop|이동|road"),
]


def _tempo(a):
    n, hop = 1024, 512
    if len(a) < n * 8:
        return 100.0, 0.0
    win = np.hanning(n).astype(np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(a, n)[::hop] * win
    mag = np.abs(np.fft.rfft(frames, axis=1))
    flux = np.maximum(0, np.diff(np.log1p(mag), axis=0)).sum(axis=1)
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")
    flux = np.maximum(flux, 0)
    fps = SR / hop
    ac = np.correlate(flux, flux, mode="full")[len(flux) - 1:]
    best, best_bpm = -1, 100.0
    for bpm in np.arange(70, 181, 0.5):
        lag = fps * 60 / bpm
        l0 = int(lag)
        v = ac[l0] * (1 - (lag - l0)) + ac[l0 + 1] * (lag - l0) if l0 + 1 < len(ac) else 0
        v *= np.exp(-0.5 * (np.log2(bpm / 110)) ** 2 / 0.6 ** 2)  # mild prior around 110 BPM
        if v > best:
            best, best_bpm = v, float(bpm)
    period = fps * 60 / best_bpm
    base = np.arange(0, len(flux), period)
    scores = []
    for off in range(int(period) + 1):
        idx = np.round(base + off).astype(int)
        scores.append(flux[idx[idx < len(flux)]].sum())
    offset = float(np.argmax(scores)) / fps
    return best_bpm, offset


def analyze_track(path):
    a = decode_pcm(path, SR, 1)
    dur = len(a) / SR
    if dur < 5:
        return None
    sec = a[: int(dur) * SR].reshape(-1, SR)
    rms = 20 * np.log10(np.sqrt((sec ** 2).mean(axis=1)) + 1e-6)
    mid = a[int(len(a) * 0.2): int(len(a) * 0.2) + SR * 60]
    bpm, off = _tempo(mid if len(mid) > SR * 10 else a)
    # shift offset to absolute time of the analysed window
    start_win = int(len(a) * 0.2) / SR if len(mid) > SR * 10 else 0.0
    period = 60.0 / bpm
    offset = (start_win + off) % period
    spec = np.abs(np.fft.rfft(mid[: SR * 20] if len(mid) else a[: SR * 20]))
    freqs = np.fft.rfftfreq(len(mid[: SR * 20]) if len(mid) else len(a[: SR * 20]), 1 / SR)
    centroid = float((spec * freqs).sum() / (spec.sum() + 1e-9))
    thirds = np.array_split(rms[rms > -60] if (rms > -60).any() else rms, 3)
    build = float(np.mean(thirds[-1]) - np.mean(thirds[0])) if len(thirds) == 3 else 0.0
    return {"duration": round(dur, 2), "bpm": round(bpm, 1), "beat_offset": round(offset, 3),
            "rms_db": round(float(np.mean(rms[rms > -60])) if (rms > -60).any() else -60.0, 1),
            "dynamics_db": round(float(np.std(rms[rms > -60])) if (rms > -60).any() else 0.0, 1),
            "build_db": round(build, 1), "centroid_hz": round(centroid)}


def classify(tracks):
    if not tracks:
        return
    med = float(np.median([t["rms_db"] for t in tracks]))
    for t in tracks:
        name = t["path"].lower()
        mood = next((m for m, pat in NAME_MOODS if re.search(pat, name)), None)
        t["mood_source"] = "name" if mood else "audio"
        if not mood:
            if t["build_db"] > 3.5 or (t["dynamics_db"] > 6 and t["bpm"] < 100):
                mood = "emotional"
            elif t["bpm"] >= 110 and t["rms_db"] >= med - 2:
                mood = "upbeat"
            elif t["rms_db"] < med - 3 or t["bpm"] < 88:
                mood = "chill"
            else:
                mood = "groove"
        t["mood"] = mood


def analyze_music(trip):
    trip = Path(trip).resolve()
    w = workdir(trip)
    media = read_json(w / "media.json") or {}
    old = {t["path"]: t for t in (read_json(w / "music.json", {}) or {}).get("tracks", [])}
    tracks = []
    for rel in media.get("music", []):
        p = trip / rel
        st = p.stat()
        if rel in old and old[rel].get("size") == st.st_size:
            t = old[rel]
        else:
            info = analyze_track(p)
            if not info:
                continue
            t = {"path": rel, "size": st.st_size, **info}
        tracks.append(t)
    classify(tracks)
    write_json(w / "music.json", {"tracks": tracks})
    log("music:", [(Path(t["path"]).name, t["bpm"], t["mood"]) for t in tracks] or "no music files (video will have no BGM)")
    return tracks
