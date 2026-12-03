"""Render plan.json into the finished vlog.

Video: every plan item becomes an exact-frame-count segment (cached by content hash, so
re-rendering after editing the plan only re-encodes what changed), joined by hard cuts.
Audio: built sample-accurately in numpy per chapter (dialogue + ducked music bed), so
hundreds of jump cuts never drift. Captions, notes, title and cards are Pillow-drawn PNGs
overlaid inside each segment (no libass needed). Loudness is normalised to the style target (-14 LUFS).
"""
import hashlib
import json
import re
import shutil
import wave
from pathlib import Path

import numpy as np

from .captions import write_srt
from .textlayer import pieces_for_item, text_png
from .util import (decode_pcm, encoder_available, ffmpeg, ffmpeg_stderr, has_filter, log, read_json,
                   workdir, write_json)

SR = 48000
ENGINE_DIR = Path(__file__).resolve().parent.parent


# ---------------- encoders ----------------
_ENC = {}


def pick_encoder(draft):
    key = "draft" if draft else "final"
    if key in _ENC:
        return _ENC[key]
    if draft:
        _ENC[key] = ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "26"]
        return _ENC[key]
    cands = []
    if encoder_available("h264_nvenc"):
        cands.append(["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "20", "-b:v", "0"])
    if encoder_available("h264_videotoolbox"):
        cands.append(["-c:v", "h264_videotoolbox", "-b:v", "16M", "-maxrate", "24M"])
    for c in cands:  # verify the hardware encoder really works on this machine
        try:
            ffmpeg(["-f", "lavfi", "-i", "color=c=black:s=640x360:d=0.2", *c, "-f", "null", "-"])
            _ENC[key] = c
            return c
        except Exception:
            continue
    _ENC[key] = None
    return None


def x264(st, draft):
    if draft:
        return ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "26"]
    hw = pick_encoder(False)
    return hw or ["-c:v", "libx264", "-preset", st["preset"], "-crf", str(st["crf"])]


# ---------------- picture filters ----------------
def _fit_chain(w, h, W, H, st):
    """Filter chain that places a w x h picture on a W x H canvas."""
    ar, AR = w / h, W / H
    eq = f"eq=saturation={st['saturation']}:contrast={st['contrast']}"
    if abs(ar - AR) / AR < 0.04:
        return f"scale={W}:{H}:flags=bicubic,setsar=1,{eq}"
    if ar >= 1.0 and ar < AR and ar / AR > 0.70:   # e.g. 4:3 action cam -> crop top/bottom a little
        return f"scale={W}:-2:flags=bicubic,crop={W}:{H},setsar=1,{eq}"
    if ar > AR:                                       # wider than canvas (e.g. 2.35) -> crop sides
        return f"scale=-2:{H}:flags=bicubic,crop={W}:{H},setsar=1,{eq}"
    # vertical/square: blurred background fill (reference-style vlogs do this for phone clips)
    bw, bh = W // 4, H // 4
    return (f"split=2[a][b];[a]scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},"
            f"boxblur=10:2,eq=brightness=-0.06,scale={W}:{H}[bg];[b]scale=-2:{H}:flags=bicubic[fg];"
            f"[bg][fg]overlay=(W-w)/2:0,setsar=1,{eq}")


def _tonemap(full=True, trc="arib-std-b67"):
    if full:
        return ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    # fallback without zscale: HLG is designed to look acceptable on SDR screens, so convert the
    # BT.2020 colours to BT.709 and lift contrast a little (PQ clips will still look flat)
    lift = "eq=contrast=1.12:saturation=1.08:gamma=0.95" if trc == "smpte2084" else "eq=contrast=1.04"
    return f"format=yuv420p10le,colorspace=all=bt709:iall=bt2020:itrc=bt2020-10:fast=1:format=yuv420p,{lift}"


def _compose_photo(src, out, W, H):
    """Upright photo on a 2W x 2H canvas (cover crop, or blurred fill for portraits)."""
    from PIL import Image, ImageFilter, ImageEnhance
    im = Image.open(src).convert("RGB")
    CW, CH = W * 2, H * 2
    ar, AR = im.width / im.height, CW / CH
    if ar >= 1.0 and ar / AR > 0.70:
        s = max(CW / im.width, CH / im.height)
        im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x, y = (im2.width - CW) // 2, (im2.height - CH) // 2
        canvas = im2.crop((x, y, x + CW, y + CH))
    else:
        s = max(CW / im.width, CH / im.height)
        bg = im.resize((max(1, round(im.width * s / 8)), max(1, round(im.height * s / 8))))
        bg = bg.filter(ImageFilter.GaussianBlur(6)).resize((round(im.width * s), round(im.height * s)))
        x, y = (bg.width - CW) // 2, (bg.height - CH) // 2
        canvas = ImageEnhance.Brightness(bg.crop((x, y, x + CW, y + CH))).enhance(0.85)
        s2 = CH / im.height
        fg = im.resize((round(im.width * s2), CH), Image.LANCZOS)
        canvas.paste(fg, ((CW - fg.width) // 2, 0))
    canvas.save(out, quality=93)


def _zoompan(motion, nf, W, H, fps):
    z0, z1 = (1.0, 1.12) if motion != "out" else (1.12, 1.0)
    if motion in ("left", "right"):
        z0 = z1 = 1.12
    z = f"{z0}+({z1}-{z0})*on/{max(1, nf - 1)}"
    if motion == "left":
        x = f"(iw-iw/zoom)*(1-on/{max(1, nf - 1)})"
    elif motion == "right":
        x = f"(iw-iw/zoom)*on/{max(1, nf - 1)}"
    else:
        x = "iw/2-(iw/zoom/2)"
    return f"zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={nf}:s={W}x{H}:fps={fps}"


def _text_graph(texts, first_input, base_label="base"):
    """Overlay chain for [(png, x, y, rs, re, fi, fo)] on [base]; returns (inputs, graph, out_label)."""
    inputs, parts, cur = [], [], base_label
    for k, (png, x, y, rs, re_, fi, fo) in enumerate(texts):
        j = first_input + k
        f = "format=rgba"
        if fi > 0:
            f += f",fade=t=in:st={rs:.3f}:d={fi:.3f}:alpha=1"
        if fo > 0:
            f += f",fade=t=out:st={max(rs, re_ - fo):.3f}:d={fo:.3f}:alpha=1"
        parts.append(f"[{j}:v]{f}[tx{k}]")
        parts.append(f"[{cur}][tx{k}]overlay=x={x}:y={y}:enable='between(t,{rs:.3f},{re_:.3f})':"
                     f"eof_action=pass:format=auto[ov{k}]")
        cur = f"ov{k}"
        inputs += ["-loop", "1", "-i", str(png)]
    return inputs, parts, cur


def render_segment(trip, it, nf, out, st, media_by_src, can_tonemap, draft, texts=()):
    W, H, fps = st["width"], st["height"], st["fps"]
    enc = x264(st, draft) if not draft else pick_encoder(True)
    dur = nf / fps
    tail = ["-an", "-frames:v", str(nf), "-r", str(fps), "-pix_fmt", "yuv420p", *enc,
            "-video_track_timescale", "90000", str(out)]
    comp = None
    if it["type"] == "color":
        src = ["-f", "lavfi", "-i", f"color=c={it.get('color', 'black')}:s={W}x{H}:r={fps}:d={dur + 0.5}"]
        base = "setsar=1"
    elif it["type"] == "photo":
        comp = out.with_suffix(".jpg")
        _compose_photo(Path(trip) / it["src"], comp, W, H)
        src = ["-loop", "1", "-framerate", str(fps), "-i", str(comp)]
        base = _zoompan(it.get("motion", "in"), nf, W, H, fps) + ",setsar=1"
    else:
        m = media_by_src[it["src"]]
        pre = ["setpts=PTS-STARTPTS"]
        if m.get("hdr") and st.get("hdr_tonemap", True):
            pre.append(_tonemap(can_tonemap, m.get("transfer")))
        base = ",".join(pre + [f"fps={fps}", _fit_chain(m["width"], m["height"], W, H, st),
                               "tpad=stop_mode=clone:stop_duration=2"])
        src = ["-ss", f"{it['in']:.3f}", "-t", f"{dur + 0.3:.3f}", "-i", str(Path(trip) / it["src"])]
    t_inputs, t_parts, last = _text_graph(list(texts), 1)
    graph = ";".join([f"[0:v]{base},format=yuv420p[base]"] + t_parts + [f"[{last}]format=yuv420p[vout]"])
    try:
        ffmpeg([*src, *t_inputs, "-filter_complex", graph, "-map", "[vout]", *tail])
    finally:
        if comp is not None:
            comp.unlink(missing_ok=True)


# ---------------- audio ----------------
def _fade_edges(a, n=384):
    n = min(n, len(a) // 2)
    if n > 0:
        r = np.linspace(0, 1, n, dtype=np.float32)[:, None]
        a[:n] *= r
        a[-n:] *= r[::-1]
    return a


def _item_audio(trip, it, nsamp, media_by_src, an_by_src, st):
    if it["type"] != "clip" or not media_by_src[it["src"]].get("has_audio"):
        return np.zeros((nsamp, 2), np.float32)
    a = decode_pcm(Path(trip) / it["src"], SR, 2, start=it["in"], dur=nsamp / SR + 0.05)
    if len(a) < nsamp:
        a = np.vstack([a, np.zeros((nsamp - len(a), 2), np.float32)])
    a = a[:nsamp].copy()
    if it["role"] == "talk":
        sdb = (an_by_src.get(it["src"]) or {}).get("speech_db")
        g = 0.0 if sdb is None else min(st["dialog_max_gain_db"], max(-8.0, st["dialog_rms_db"] - sdb))
        a *= 10 ** (g / 20)
    else:
        a *= st["orig_gain_montage"]
    if "audio_gain" in it:
        a *= float(it["audio_gain"])
    return _fade_edges(a)


_TRACKS = {}


def _track(trip, path):
    if path not in _TRACKS:
        a = decode_pcm(Path(trip) / path, SR, 2)
        rms = float(np.sqrt(np.mean(a ** 2)) + 1e-9)
        _TRACKS.clear()  # keep memory small: one decoded track at a time
        _TRACKS[path] = a * (10 ** (-18 / 20) / rms)
    return _TRACKS[path]


def _music_bed(trip, music, total, start_beat):
    if not music:
        return np.zeros((total, 2), np.float32)
    tr = _track(trip, music["path"])
    pos = int(float(music.get("start", 0)) * SR) % max(1, len(tr))
    loop_start = int(start_beat * SR) % max(1, len(tr))
    xf = int(1.5 * SR)
    out = np.zeros((total, 2), np.float32)
    o = 0
    while o < total:
        seg = tr[pos:]
        take = min(len(seg), total - o)
        chunk = seg[:take].copy()
        if o > 0 and take > xf:  # crossfade the loop point
            ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
            chunk[:xf] *= ramp
            out[o - xf:o] *= ramp[::-1]
            out[o - xf:o] += chunk[:xf]
            out[o:o + take - xf] = chunk[xf:take]
            o += take - xf
        else:
            out[o:o + take] = chunk
            o += take
        pos = loop_start
    return out


def _envelope(spans, total, st):
    env = np.zeros(total, np.float32)
    for a, b, g in spans:
        env[a:b] = g
    ramp = max(1, int(st["music_ramp"] * SR / 100))
    dec = env[::100]
    k = np.ones(ramp, np.float32) / ramp
    sm = np.convolve(np.pad(dec, (ramp // 2, ramp - ramp // 2 - 1), mode="edge"), k, mode="valid")
    return np.interp(np.arange(total), np.arange(len(sm)) * 100, sm).astype(np.float32)


# ---------------- main ----------------
def _hash(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def _safe(name):
    return re.sub(r'[\\/:*?"<>|]+', "_", name).strip() or "vlog"


def render(trip, st, draft=False):
    trip = Path(trip).resolve()
    w = workdir(trip)
    plan = read_json(w / "plan.json")
    if not plan:
        raise SystemExit("no plan.json - run plan first")
    st = dict(st)
    if draft:
        st.update(width=960, height=540)
    W, H, fps = st["width"], st["height"], st["fps"]
    media = read_json(w / "media.json")["media"]
    media_by_src = {m["path"]: m for m in media}
    media_by_src.update({m["jpg"]: m for m in media if m["kind"] == "photo"})
    an_by_src = {}
    for m in media:
        a = read_json(w / "analysis" / f"{m['id']}.json")
        if a:
            an_by_src[m["path"]] = {"speech_db": a.get("speech_db")}
    can_tm = has_filter("zscale") and has_filter("tonemap")
    if not can_tm and any(m.get("hdr") for m in media):
        log("warning: ffmpeg lacks zscale/tonemap - HDR clips use a simpler colour conversion")

    rdir = w / ("render_draft" if draft else "render")
    sdir = rdir / "segs"
    sdir.mkdir(parents=True, exist_ok=True)

    # timeline in frames
    flat = []
    frame = 0
    for ci, ch in enumerate(plan["chapters"]):
        for it in ch["items"]:
            dur = it["dur"] if it["type"] in ("photo", "color") else it["out"] - it["in"]
            nf = max(1, round(dur * fps))
            flat.append((ci, it, frame, nf))
            frame += nf
    total_frames = frame
    total_s = total_frames / fps
    log(f"rendering {len(flat)} shots, {total_s / 60:.1f} min, {W}x{H}@{fps}{' DRAFT' if draft else ''}")

    # ---- on-screen text events (timeline seconds) ----
    events = []
    for ci, it, f0, nf in flat:
        t0, t1 = f0 / fps, (f0 + nf) / fps
        for rs, re_, txt in it.get("captions", []) or []:
            s, e = t0 + rs, min(t1, t0 + re_)
            if e - s > 0.15 and str(txt).strip():
                events.append({"kind": "talk", "start": s, "end": e, "text": txt})
        if it.get("note"):
            events.append({"kind": "note", "start": t0 + 0.15, "end": min(t1, t0 + 0.15 + st["note_dur"]),
                           "text": it["note"]})
        if it.get("title"):
            events.append({"kind": "title", "start": t0 + 0.2, "end": t1 - 0.05, "text": it["title"].get("text", "")})
            if it["title"].get("sub"):
                events.append({"kind": "sub", "start": t0 + 0.6, "end": t1 - 0.05, "text": it["title"]["sub"]})
        if it.get("card"):
            events.append({"kind": "card", "start": t0 + 0.2, "end": t1, "text": it["card"].get("text", "")})
            if it["card"].get("sub"):
                events.append({"kind": "cardsub", "start": t0 + 0.35, "end": t1, "text": it["card"]["sub"]})
    end = plan.get("end_card") or {}
    if end.get("text"):
        events.append({"kind": "title", "start": max(0, total_s - st["fade_out"] - 3.5), "end": total_s - 0.3,
                       "text": end["text"]})
        if end.get("sub"):
            events.append({"kind": "sub", "start": max(0, total_s - st["fade_out"] - 3.0), "end": total_s - 0.3,
                           "text": end["sub"]})
    events = [e for e in events if str(e["text"]).strip()]
    events.sort(key=lambda e: e["start"])
    # style 'captions': false -> dialogue captions only go to the .srt (e.g. to edit them in CapCut)
    burn = [e for e in events if st.get("captions", True) or e["kind"] != "talk"]

    # ---- video segments (text burned in per segment) ----
    enc_sig = x264(st, draft)
    tdir = rdir / "text"
    names = []
    for k, (ci, it, f0, nf) in enumerate(flat):
        texts = []
        for kind, txt, rs, re_, fi, fo in pieces_for_item(burn, f0 / fps, (f0 + nf) / fps):
            png, x, y = text_png(kind, txt, st, W, H, tdir)
            texts.append((png, x, y, rs, re_, fi, fo))
        key = _hash({"it": {x: it.get(x) for x in ("type", "src", "in", "out", "dur", "motion", "color")},
                     "nf": nf, "W": W, "H": H, "fps": fps, "enc": enc_sig,
                     "look": [st["saturation"], st["contrast"], st.get("hdr_tonemap")],
                     "text": [(p.name, x, y, rs, re_, fi, fo) for p, x, y, rs, re_, fi, fo in texts]})
        out = sdir / f"{key}.mp4"
        if not out.exists():
            render_segment(trip, it, nf, out.with_suffix(".tmp.mp4"), st, media_by_src, can_tm, draft, texts)
            out.with_suffix(".tmp.mp4").replace(out)
        names.append(out.name)
        if k % 20 == 0:
            log(f"  video {k + 1}/{len(flat)}")
    keep = set(names)
    for f in sdir.glob("*.mp4"):
        if f.name not in keep:
            f.unlink()
    (rdir / "list.txt").write_text("".join(f"file 'segs/{n}'\n" for n in names), encoding="utf-8")

    # ---- audio, chapter by chapter ----
    wav_path = rdir / "mix.wav"
    wf = wave.open(str(wav_path), "wb")
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    sample_at = lambda fr: int(round(fr * SR / fps))  # noqa: E731
    peak_seen = 0.0
    chunks = []
    for ci, ch in enumerate(plan["chapters"]):
        items = [x for x in flat if x[0] == ci]
        if not items:
            continue
        c0, c1 = sample_at(items[0][2]), sample_at(items[-1][2] + items[-1][3])
        n = c1 - c0
        dialog = np.zeros((n, 2), np.float32)
        spans = []
        for _, it, f0, nf in items:
            a0, a1 = sample_at(f0) - c0, sample_at(f0 + nf) - c0
            dialog[a0:a1] += _item_audio(trip, it, a1 - a0, media_by_src, an_by_src, st)
            g = st["music_gain_talk"] if it["role"] == "talk" else st["music_gain_montage"]
            if "music_gain" in it:
                g = float(it["music_gain"])
            spans.append((a0, a1, g))
        music = ch.get("music")
        bed = _music_bed(trip, music, n, float(music.get("start", 0)) if music else 0)
        env = _envelope(spans, n, st)
        bed *= env[:, None]
        fi, fo = int(0.3 * SR), int(0.6 * SR)
        bed[:fi] *= np.linspace(0, 1, min(fi, n), dtype=np.float32)[:, None][:len(bed[:fi])]
        bed[-fo:] *= np.linspace(1, 0, min(fo, n), dtype=np.float32)[:, None][-len(bed[-fo:]):]
        mix = dialog + bed
        if ci == len(plan["chapters"]) - 1:
            fl = min(n, int(st["fade_out"] * SR))
            mix[-fl:] *= np.linspace(1, 0, fl, dtype=np.float32)[:, None]
        peak_seen = max(peak_seen, float(np.abs(mix).max()) if n else 0)
        chunks.append(mix)
        wf.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
        log(f"  audio chapter {ci + 1}/{len(plan['chapters'])}")
    wf.close()
    del chunks

    # loudness: measure, then gain + limiter in the final pass
    err = ffmpeg_stderr(["-i", str(wav_path), "-af", "ebur128", "-f", "null", "-"])
    summ = err[err.rfind("Summary:"):]
    m = re.search(r"I:\s+(-?[0-9.]+) LUFS", summ)
    measured = float(m.group(1)) if m else st["target_lufs"]
    gain = max(-20.0, min(20.0, st["target_lufs"] - measured))

    # ---- final mux ----
    odir = w / "output"
    odir.mkdir(exist_ok=True)
    base = _safe(plan.get("title", "vlog"))
    out = odir / f"{base}{'_draft' if draft else ''}.mp4"
    vf = f"fade=t=out:st={max(0, total_s - st['fade_out']):.3f}:d={st['fade_out']},format=yuv420p"
    ffmpeg(["-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "mix.wav", "-map", "0:v", "-map", "1:a",
            "-vf", vf, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.85:level=false",
            *x264(st, draft), "-r", str(fps), "-c:a", "aac", "-b:a", "256k", "-ar", str(SR),
            "-movflags", "+faststart", "-t", f"{total_s:.3f}", str(out.resolve())], cwd=rdir)
    write_srt(odir / f"{base}.srt", events)
    cred = trip / "music" / "CREDITS.txt"
    if cred.exists():
        shutil.copy(cred, odir / "음악_출처.txt")
    lines = []
    for ci, ch in enumerate(plan["chapters"]):
        items = [x for x in flat if x[0] == ci]
        if items:
            s = items[0][2] / fps
            lines.append(f"{int(s // 60):02d}:{int(s % 60):02d} {ch['name']}")
    (odir / "chapters.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(rdir / "render_info.json", {"output": out.name, "seconds": total_s, "shots": len(flat),
                                           "measured_lufs": measured, "gain_db": gain, "W": W, "H": H, "fps": fps})
    log(f"done: {out}  ({total_s / 60:.1f} min)")
    return out
