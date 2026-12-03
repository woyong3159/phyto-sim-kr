"""Scan the trip folder, read metadata, put everything in shooting order.

Writes _autopilot/media.json. Photos (incl. iPhone HEIC) are normalised to upright JPEGs
in _autopilot/photos/ so the renderer never has to deal with HEIC or EXIF rotation.
"""
import collections
import datetime as dt
import os
import re
import time
from pathlib import Path

from .util import (AUDIO_EXT, PHOTO_EXT, VIDEO_EXT, ffprobe, log, parse_iso, read_json,
                   time_from_filename, workdir, write_json)

MUSIC_DIRS = {"music", "bgm", "음악", "노래", "배경음악"}
SKIP_EXT = {".lrv", ".thm", ".aae", ".xmp"}
RAW360_EXT = {".insv", ".insp", ".360"}  # unstitched 360 originals: export a normal mp4 from the camera app first


def _iso6709(s):
    m = re.match(r"([+-]\d+(?:\.\d+)?)([+-]\d+(?:\.\d+)?)", s or "")
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)


def _video_meta(p):
    info = ffprobe(p)
    fmt = info.get("format", {})
    tags = {k.lower(): v for k, v in (fmt.get("tags") or {}).items()}
    vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video" and
          not (s.get("disposition") or {}).get("attached_pic")]
    aus = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    if not vs:
        return None
    v = vs[0]
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    rot = int(float((v.get("tags") or {}).get("rotate", rot)))
    if abs(rot) % 180 == 90:
        w, h = h, w
    num, den = (v.get("avg_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den) if float(den) else 30.0
    trc = (v.get("color_transfer") or "").lower()
    lat, lon = _iso6709(tags.get("com.apple.quicktime.location.iso6709") or tags.get("location"))
    t_apple = parse_iso(tags.get("com.apple.quicktime.creationdate"))
    t_ct = parse_iso(tags.get("creation_time"))
    return {
        "duration": float(fmt.get("duration") or v.get("duration") or 0), "width": w, "height": h,
        "fps": round(fps, 3), "rotation": rot, "codec": v.get("codec_name"),
        "has_audio": bool(aus), "hdr": trc in ("arib-std-b67", "smpte2084"), "transfer": trc,
        "pix_fmt": v.get("pix_fmt"), "lat": lat, "lon": lon,
        "_t_offset": t_apple, "_t_utc": t_ct,
    }


def _photo_meta(p, out_jpg):
    from PIL import Image, ImageOps
    try:
        import pillow_heif  # noqa: F401
        pillow_heif.register_heif_opener()
    except Exception:
        pass
    try:
        im = Image.open(p)
    except Exception as e:
        log("cannot open photo", p.name, e)
        return None
    exif = im.getexif()
    sub = exif.get_ifd(0x8769) if exif else {}
    t = parse_iso(str(sub.get(36867) or exif.get(306) or ""))
    off = sub.get(36881)  # OffsetTimeOriginal
    if t and off and not t[1]:
        t = parse_iso(f"{t[0]:%Y-%m-%d %H:%M:%S}{off}")
    lat = lon = None
    try:
        g = exif.get_ifd(0x8825)
        if g and 2 in g and 4 in g:
            def deg(v):
                return float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
            lat = deg(g[2]) * (-1 if g.get(1) == "S" else 1)
            lon = deg(g[4]) * (-1 if g.get(3) == "W" else 1)
    except Exception:
        pass
    im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail((3840, 3840))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_jpg, quality=92)
    return {"width": im.width, "height": im.height, "lat": lat, "lon": lon,
            "_t_offset": t if (t and t[1]) else None, "_t_local": t if (t and not t[1]) else None}


def _resolve_times(items):
    """Pick one local wall-clock time per file. Priority: timestamp with explicit UTC offset >
    time in filename > EXIF local time > UTC creation_time shifted by the trip's offset > mtime."""
    offsets = [it["_t_offset"][2] for it in items if it.get("_t_offset")]
    if offsets:
        trip_off = collections.Counter(offsets).most_common(1)[0][0]
    else:
        trip_off = -time.timezone // 60 if not time.daylight else -time.altzone // 60
    for it in items:
        t, src = None, None
        if it.get("_t_offset"):
            t, src = it["_t_offset"][0], "metadata+offset"
        if t is None:
            t = time_from_filename(Path(it["path"]).name)
            src = "filename" if t else None
        if t is None and it.get("_t_local"):
            t, src = it["_t_local"][0], "exif"
        if t is None and it.get("_t_utc"):
            base, has_off, off = it["_t_utc"]
            t = base + dt.timedelta(minutes=(trip_off - (off or 0)) if has_off else 0)
            src = "creation_time"
        if t is None:
            t, src = dt.datetime.fromtimestamp(it["mtime"]), "file_mtime"
        it["time"] = t.strftime("%Y-%m-%dT%H:%M:%S")
        it["time_source"] = src
        for k in [k for k in it if k.startswith("_t")]:
            del it[k]


def _walk(trip):
    """All files under the trip folder, skipping folders that start with '_' or '.'
    (the autopilot's own work folder, the engine, Python environments, system folders)."""
    for root, dirs, files in os.walk(trip):
        dirs[:] = sorted(d for d in dirs if not d.startswith((".", "_")) and d.lower() not in ("node_modules",))
        for f in sorted(files):
            if not f.startswith((".", "~$")):
                yield Path(root) / f


def _trip_day(iso):
    """Calendar day of the trip; a night out until 5 am still belongs to the day before."""
    return (dt.datetime.fromisoformat(iso) - dt.timedelta(hours=5)).date()


def _keep_days(items, days):
    """days: [1, 2] (trip day numbers) or ["2026-11-20", ...] (dates). Day 1 is the first day with at
    least 3 files, so a stray old photo does not shift the numbering."""
    counts = collections.Counter(_trip_day(i["time"]) for i in items)
    real = sorted(d for d, n in counts.items() if n >= 3) or sorted(counts)
    day0 = real[0]
    want_dates = {str(d) for d in days if isinstance(d, str)}
    want_nums = {int(d) for d in days if not isinstance(d, str)}
    keep = []
    for it in items:
        d = _trip_day(it["time"])
        if str(d) in want_dates or (d - day0).days + 1 in want_nums:
            keep.append(it)
    return keep


def ingest(trip, style=None):
    style = style or {}
    trip = Path(trip).resolve()
    w = workdir(trip)
    old = {m["path"]: m for m in (read_json(w / "media.json", {}) or {}).get("media", [])}
    items, music, raw360 = [], [], []
    for p in _walk(trip):
        rel = p.relative_to(trip).as_posix()
        ext = p.suffix.lower()
        in_music = any(part.lower() in MUSIC_DIRS for part in p.relative_to(trip).parts[:-1])
        if ext in AUDIO_EXT or (in_music and ext in VIDEO_EXT):
            music.append(rel)
            continue
        if ext in RAW360_EXT:
            raw360.append(rel)
            continue
        if ext in SKIP_EXT or (ext not in VIDEO_EXT and ext not in PHOTO_EXT):
            continue
        st = p.stat()
        prev = old.get(rel)
        if prev and prev.get("size") == st.st_size and abs(prev.get("mtime", 0) - st.st_mtime) < 1:
            items.append(prev)
            continue
        base = {"path": rel, "size": st.st_size, "mtime": st.st_mtime}
        if ext in VIDEO_EXT:
            m = _video_meta(p)
            if not m or m["duration"] < 0.5:
                log("skip (no video stream / too short):", rel)
                continue
            base.update(kind="video", **m)
        else:
            jpg = w / "photos" / (re.sub(r"[^\w\-]", "_", rel) + ".jpg")
            m = _photo_meta(p, jpg)
            if not m:
                continue
            base.update(kind="photo", jpg=jpg.relative_to(trip).as_posix(), **m)
        items.append(base)
    fresh = [it for it in items if any(k.startswith("_t") for k in it) or "time" not in it]
    if fresh:
        _resolve_times(items if len(fresh) == len(items) else fresh)
    # live photos: a <=3.6 s video sharing its name stem with a photo
    stems = {Path(it["path"]).with_suffix("").as_posix().lower() for it in items if it["kind"] == "photo"}
    for it in items:
        it["live_photo"] = bool(it["kind"] == "video" and it["duration"] <= 3.6 and
                                Path(it["path"]).with_suffix("").as_posix().lower() in stems)
    items.sort(key=lambda it: (it["time"], it["path"]))
    days_all = {str(d): n for d, n in sorted(collections.Counter(_trip_day(i["time"]) for i in items).items())}
    if style.get("days") and items:
        items = _keep_days(items, style["days"])
        log(f"only days {style['days']}: kept {len(items)} files")
    for i, it in enumerate(items):
        it["id"] = f"m{i:04d}"
    vids = [i for i in items if i["kind"] == "video" and not i["live_photo"]]
    summary = {
        "videos": len(vids), "photos": sum(1 for i in items if i["kind"] == "photo"),
        "live_photo_clips_skipped": sum(1 for i in items if i["live_photo"]),
        "music_files": len(music), "raw_video_minutes": round(sum(i["duration"] for i in vids) / 60, 1),
        "first": items[0]["time"] if items else None, "last": items[-1]["time"] if items else None,
        "hdr_clips": sum(1 for i in vids if i.get("hdr")), "vertical_clips": sum(1 for i in vids if i["height"] > i["width"]),
        "time_sources": dict(collections.Counter(i["time_source"] for i in items)),
        "raw_360_skipped": raw360[:20],
        "files_per_day": days_all, "only_days": style.get("days") or None,
    }
    write_json(w / "media.json", {"trip": trip.name, "summary": summary, "media": items, "music": music})
    log("ingest:", summary)
    return summary
