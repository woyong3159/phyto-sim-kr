"""Per-clip analysis: speech (faster-whisper, word timestamps), audio level, picture quality.

Writes _autopilot/analysis/<id>.json and a contact sheet _autopilot/sheets/<id>.jpg
(12 frames with timestamps) that Claude can open to see what each clip shows.
Results are cached; re-running only analyses new or changed files.
"""
import math
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from .util import decode_pcm, log, read_json, tool, workdir, write_json

SAMPLE_W, SAMPLE_H = 320, 180
ANALYSIS_VERSION = 4  # bump to re-analyse cached clips after engine changes
HALLUCINATIONS = re.compile(r"(구독|좋아요|시청해\s*주셔서|감사합니다\.?$|MBC|KBS|SBS|자막|뉴스\s*[가-힣]+입니다|"
                            r"다음\s*영상|thank you for watching)", re.I)
EXCLAIM = re.compile(r"^(우와|와+|대박|미쳤|헐|진짜|뭐야|어떡해|미친|오+|아니|ㄷㄷ|짱|최고|예쁘|맛있|좋다|개[가-힣]|야+$)")
LAUGH = re.compile(r"(ㅋ{2,}|하하|크크|푸하|히히|\(웃음\)|\[웃음\])")


# ---------------- speech ----------------
class Transcriber:
    def __init__(self, model_name="auto", language="ko", speech_minutes=0.0, hotwords=""):
        import os
        from .gpu import add_cuda_dll_dirs, gpu_ok
        add_cuda_dll_dirs()
        from faster_whisper import WhisperModel
        cuda = gpu_ok()  # tested in a separate process: broken CUDA libraries can crash instead of raising
        auto = model_name == "auto"
        if auto:
            # GPU: best model. CPU: the accurate turbo model when the footage is short enough and the
            # CPU is strong; otherwise the small model (fast, a bit less accurate captions).
            big_cpu = (os.cpu_count() or 4) >= 8 and speech_minutes <= 60
            model_name = "large-v3-turbo" if cuda or big_cpu else "small"
        self.model = None
        if cuda:
            try:
                log(f"loading speech model {model_name} on GPU (first run downloads it)")
                self.model = WhisperModel(model_name, device="cuda", compute_type="float16")
            except Exception as e:  # missing CUDA/cuDNN libraries: fall back to CPU
                log("GPU speech model failed, using CPU:", str(e)[:120])
                if auto:
                    model_name = "small" if speech_minutes > 60 else model_name
        if self.model is None:
            log(f"loading speech model {model_name} on CPU (first run downloads it)")
            self.model = WhisperModel(model_name, device="cpu", compute_type="int8")
        self.language = language
        self.name = model_name
        self.hotwords = hotwords

    def _run(self, audio16k, vad=True, hot=True):
        segs, _ = self.model.transcribe(
            audio16k, language=self.language, word_timestamps=True, vad_filter=vad,
            vad_parameters={"min_silence_duration_ms": 400}, condition_on_previous_text=False,
            beam_size=5, hotwords=(self.hotwords or None) if hot else None)
        out = []
        for s in segs:
            text = s.text.strip()
            # silence mis-heard as words / loops / garbage are dropped; merely uncertain speech is kept
            # (it still marks where people talk) and flagged so its captions get checked
            if not text or (s.no_speech_prob > 0.6 and s.avg_logprob < -0.8) or s.compression_ratio > 2.4 \
                    or s.avg_logprob < -1.7:
                continue
            if HALLUCINATIONS.search(text) and len(text) < 25 and s.avg_logprob < -0.5:
                continue
            words = [[round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)]
                     for w in (s.words or []) if w.word.strip()]
            if words:
                out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": text, "words": words,
                            "logprob": round(s.avg_logprob, 2), "uncertain": s.avg_logprob < -1.0})
        return out

    def transcribe(self, audio16k):
        out = self._run(audio16k)
        # Whisper sometimes "repeats" an earlier sentence over new speech (squashed word timings).
        # Re-listen to such a segment on its own; keep the repeat only if it is heard again.
        # The name/place hints can also be "echoed" over unclear speech: re-listen without them.
        hot = {_norm(h) for h in (self.hotwords or "").split() if _norm(h)}
        for i, seg in enumerate(out):
            prev = [_norm(x["text"]) for x in out[max(0, i - 3):i]]
            squashed = sum(1 for w in seg["words"] if w[1] - w[0] < 0.03) >= 2
            ws = [_norm(w[2]) for w in seg["words"] if _norm(w[2])]
            echo = bool(hot) and len(ws) >= 2 and sum(1 for x in ws if any(h in x for h in hot)) / len(ws) >= 0.6
            if not ((_norm(seg["text"]) in prev and len(_norm(seg["text"])) >= 4) or squashed or echo):
                continue
            a = max(0.0, seg["start"] - 0.3)
            b = seg["end"] + 0.3
            redo = self._run(audio16k[int(a * 16000):int(b * 16000)], vad=False, hot=not echo)
            words = [[round(w[0] + a, 2), round(w[1] + a, 2), w[2], w[3]] for r in redo for w in r["words"]]
            if words:
                lp = min(r["logprob"] for r in redo)
                seg.update(text=" ".join(r["text"] for r in redo), words=words, logprob=round(lp, 2),
                           uncertain=lp < -1.0)
            else:
                seg.update(text="", words=[], unclear=True)
        return [s for s in out if s["words"]]


def _norm(t):
    return re.sub(r"[^0-9a-zA-Z가-힣]", "", t)


def _rms_db(a, sr, hop=0.1):
    n = int(sr * hop)
    if len(a) < n:
        return np.array([-90.0])
    frames = a[: len(a) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-6)


# ---------------- picture ----------------
def _sample_frames(path, duration, fast=True):
    """Yield (t, rgb uint8 [H,W,3]) samples. fast=True decodes keyframes only."""
    vf = (f"scale={SAMPLE_W}:{SAMPLE_H}:force_original_aspect_ratio=decrease,"
          f"pad={SAMPLE_W}:{SAMPLE_H}:(ow-iw)/2:(oh-ih)/2,showinfo")
    if not fast:
        vf = "fps=1," + vf
    args = [tool("ffmpeg"), "-hide_banner", "-nostdin", "-loglevel", "info"]
    if fast:
        args += ["-skip_frame", "nokey"]
    args += ["-i", str(path), "-an", "-vf", vf, "-fps_mode", "vfr", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    errf = tempfile.TemporaryFile()
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=errf)
    size = SAMPLE_W * SAMPLE_H * 3
    frames = []
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            break
        frames.append(np.frombuffer(buf, dtype=np.uint8).reshape(SAMPLE_H, SAMPLE_W, 3))
    proc.wait()
    errf.seek(0)
    times = [float(x) for x in re.findall(rb"pts_time:\s*([0-9.]+)", errf.read())]
    n = min(len(times), len(frames))
    return list(zip(times[:n], frames[:n]))


def _frame_stats(rgb, content_box):
    x0, y0, x1, y1 = content_box
    a = rgb[y0:y1, x0:x1].astype(np.float32)
    g = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0)
    rg, yb = a[..., 0] - a[..., 1], 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    colorful = math.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * math.sqrt(rg.mean() ** 2 + yb.mean() ** 2)
    hist, _ = np.histogram(g, bins=16, range=(0, 256))
    hue_h = np.histogram2d(rg.ravel(), yb.ravel(), bins=4, range=[[-128, 128], [-128, 128]])[0].ravel()
    sig = np.concatenate([hist / hist.sum(), hue_h / hue_h.sum()])
    small = np.asarray(g[:: max(1, g.shape[0] // 24), :: max(1, g.shape[1] // 40)], dtype=np.float32)
    return {"sharp": float(lap.var()), "bright": float(g.mean()), "sat": float(sat.mean()),
            "colorful": float(colorful)}, sig, small


def _content_box(w, h):
    if not w or not h:
        return (0, 0, SAMPLE_W, SAMPLE_H)
    s = min(SAMPLE_W / w, SAMPLE_H / h)
    cw, ch = int(w * s), int(h * s)
    x0, y0 = (SAMPLE_W - cw) // 2, (SAMPLE_H - ch) // 2
    return (x0 + 1, y0 + 1, x0 + cw - 1, y0 + ch - 1)


def _contact_sheet(samples, out, label):
    from PIL import Image, ImageDraw
    if not samples:
        return
    idx = np.linspace(0, len(samples) - 1, min(12, len(samples))).astype(int)
    sheet = Image.new("RGB", (4 * SAMPLE_W, 3 * (SAMPLE_H + 18) + 22), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    d.text((6, 4), label, fill=(255, 255, 0))
    for k, i in enumerate(idx):
        t, rgb = samples[i]
        x, y = (k % 4) * SAMPLE_W, 22 + (k // 4) * (SAMPLE_H + 18)
        sheet.paste(Image.fromarray(rgb), (x, y))
        d.text((x + 4, y + SAMPLE_H + 2), f"{int(t // 60):02d}:{t % 60:04.1f}", fill=(255, 255, 255))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)


def analyze_clip(trip, m, transcriber=None):
    p = Path(trip) / m["path"]
    res = {"id": m["id"], "path": m["path"], "duration": m["duration"], "key": [m["size"], m["mtime"]],
           "version": ANALYSIS_VERSION, "speech_model": transcriber.name if transcriber else None,
           "hotwords": transcriber.hotwords if transcriber else ""}
    # audio
    speech, level = [], None
    if m.get("has_audio"):
        a = decode_pcm(p, 16000, 1)
        db = _rms_db(a, 16000)
        res["audio_db_p50"] = round(float(np.percentile(db, 50)), 1)
        res["audio_db_p95"] = round(float(np.percentile(db, 95)), 1)
        res["level_db_10hz"] = [round(float(x), 1) for x in db]
        if transcriber is not None and len(a) > 16000 * 0.8 and res["audio_db_p95"] > -50:
            speech = transcriber.transcribe(a)
        if speech:
            mask = np.zeros(len(db), bool)
            for s in speech:
                mask[int(s["start"] * 10):int(s["end"] * 10) + 1] = True
            level = float(10 * np.log10(np.mean(10 ** (db[mask[:len(db)]] / 10)) + 1e-9)) if mask.any() else None
    res["speech"] = speech
    res["speech_db"] = round(level, 1) if level is not None else None
    for s in speech:
        s["laugh"] = len(LAUGH.findall(s["text"]))
        s["exclaim"] = sum(1 for w in s["words"] if EXCLAIM.match(w[2].strip(".,!?~ ")))
        s["question"] = s["text"].count("?")
    # picture
    samples = _sample_frames(p, m["duration"], fast=True)
    if len(samples) < max(3, m["duration"] / 4):
        samples = _sample_frames(p, m["duration"], fast=False)
    box = _content_box(m["width"], m["height"])
    pics, prev = [], None
    for t, rgb in samples:
        st, sig, small = _frame_stats(rgb, box)
        st["motion"] = float(np.abs(small - prev).mean()) if prev is not None and prev.shape == small.shape else None
        prev = small
        st["t"] = round(t, 2)
        st["sig"] = [round(float(x), 3) for x in sig]
        pics.append(st)
    for i, st in enumerate(pics):  # motion of first frame = next frame's
        if st["motion"] is None:
            st["motion"] = pics[i + 1]["motion"] if i + 1 < len(pics) else 0.0
    res["frames"] = pics
    sharp = [f["sharp"] for f in pics] or [0]
    res["sharp_p50"] = round(float(np.median(sharp)), 1)
    res["sat_p50"] = round(float(np.median([f["sat"] for f in pics] or [0])), 3)
    res["log_like"] = bool(res["sat_p50"] < 0.12)  # flat log profile / very washed out
    w = workdir(trip)
    label = f"{m['id']}  {m['path']}  {m['time']}  {m['duration']:.0f}s" + (f"  speech:{len(speech)}" if speech else "")
    _contact_sheet(samples, w / "sheets" / f"{m['id']}.jpg", label)
    return res


def analyze(trip, style):
    trip = Path(trip).resolve()
    w = workdir(trip)
    media = read_json(w / "media.json")
    if not media:
        raise SystemExit("run ingest first")
    hot = " ".join(str(x) for x in style.get("hotwords") or [])
    todo = []
    for m in media["media"]:
        if m["kind"] != "video" or m.get("live_photo"):
            continue
        out = w / "analysis" / f"{m['id']}.json"
        old = read_json(out)
        if (old and old.get("key") == [m["size"], m["mtime"]] and old.get("path") == m["path"]
                and old.get("version") == ANALYSIS_VERSION
                and not (m.get("has_audio") and not old.get("speech_model"))
                and old.get("hotwords", "") == hot):
            continue
        todo.append((m, out))
    if not todo:
        log("analysis up to date")
        return
    tr = None  # speech is always needed: it finds the conversations even without captions
    if any(m.get("has_audio") for m, _ in todo):
        try:
            mins = sum(m["duration"] for m, _ in todo if m.get("has_audio")) / 60
            tr = Transcriber(style.get("whisper_model", "auto"), style.get("language", "ko"), mins, hot)
        except Exception as e:  # keep going without speech; plan falls back to audio level
            log("speech model unavailable:", e)
    total = sum(m["duration"] for m, _ in todo)
    done = 0.0
    for m, out in todo:
        res = analyze_clip(trip, m, tr)
        write_json(out, res)
        done += m["duration"]
        log(f"analysed {m['path']} ({done / total * 100:.0f}% of {total / 60:.1f} min) "
            f"speech segments={len(res['speech'])}")
