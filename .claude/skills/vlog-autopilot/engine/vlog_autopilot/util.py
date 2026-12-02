"""Shared helpers: tool discovery, subprocess, ffprobe, json io, time parsing."""
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import time
import sys
from pathlib import Path

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mts", ".m2ts", ".avi", ".mkv", ".insv", ".lrv"}
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".dng"}
AUDIO_EXT = {".mp3", ".m4a", ".wav", ".aac", ".flac", ".ogg"}
WORKDIR = "_autopilot"

_TOOLS = {}


LOGFILE = None  # set by autopilot.py: <trip>/_autopilot/run.log (lets Claude follow long runs)


def log(*a):
    msg = " ".join(str(x) for x in a)
    try:
        print("[autopilot]", msg, flush=True)
    except UnicodeEncodeError:  # Windows consoles without UTF-8
        print("[autopilot]", msg.encode("ascii", "replace").decode(), flush=True)
    if LOGFILE:
        try:
            with open(LOGFILE, "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S ") + msg + "\n")
        except OSError:
            pass


def keep_awake():
    """Stop the computer from sleeping while this process runs (released automatically on exit)."""
    try:
        if sys.platform.startswith("win"):
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # CONTINUOUS|SYSTEM_REQUIRED
        elif sys.platform == "darwin" and shutil.which("caffeinate"):
            subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
    except Exception:
        pass


def tool(name):
    """Return path of ffmpeg/ffprobe: env var, PATH, then the static-ffmpeg pip package."""
    if name in _TOOLS:
        return _TOOLS[name]
    env = os.environ.get("AUTOPILOT_" + name.upper())
    path = env
    # setup scripts record the ffmpeg folder they installed (PATH may not be refreshed yet)
    pin = Path(__file__).resolve().parent.parent / "ffmpeg_path.txt"
    if not path and pin.exists():
        d = Path(pin.read_text(encoding="utf-8-sig").strip().strip('"'))
        for cand in (d / name, d / f"{name}.exe"):
            if cand.exists():
                path = str(cand)
                break
    path = path or shutil.which(name)
    if not path:
        try:
            from static_ffmpeg import run as sf
            ff, fp = sf.get_or_fetch_platform_executables_else_raise()
            path = ff if name == "ffmpeg" else fp
        except Exception:
            path = None
    if not path:
        sys.exit(f"{name} not found. Run setup (see SKILL.md) or `python autopilot.py doctor`.")
    _TOOLS[name] = path
    return path


def run(args, check=True, capture=True, cwd=None):
    r = subprocess.run(args, capture_output=capture, text=True, cwd=cwd,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError(f"command failed ({r.returncode}): {' '.join(map(str, args))[:400]}\n{(r.stderr or '')[-2500:]}")
    return r


def ffmpeg(args, cwd=None, check=True):
    return run([tool("ffmpeg"), "-hide_banner", "-nostdin", "-y", "-loglevel", "error"] + list(map(str, args)),
               check=check, cwd=cwd)


def ffmpeg_stderr(args, cwd=None):
    """Run ffmpeg keeping info-level stderr (for filters that print measurements)."""
    return run([tool("ffmpeg"), "-hide_banner", "-nostdin", "-nostats"] + list(map(str, args)),
               check=False, cwd=cwd).stderr


def ffprobe(path):
    r = run([tool("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
            check=False)
    try:
        return json.loads(r.stdout or "{}")
    except json.JSONDecodeError:
        return {}


def has_filter(name):
    out = run([tool("ffmpeg"), "-hide_banner", "-filters"], check=False).stdout
    return re.search(rf"\s{re.escape(name)}\s", out) is not None


def encoder_available(name):
    out = run([tool("ffmpeg"), "-hide_banner", "-encoders"], check=False).stdout
    return re.search(rf"\s{re.escape(name)}\s", out) is not None


def read_json(p, default=None):
    p = Path(p)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def workdir(trip):
    w = Path(trip) / WORKDIR
    w.mkdir(parents=True, exist_ok=True)
    return w


def decode_pcm(path, sr=16000, channels=1, start=None, dur=None):
    """Decode audio to float32 numpy array via ffmpeg (no PyAV needed)."""
    import numpy as np
    args = [tool("ffmpeg"), "-v", "error", "-nostdin"]
    if start is not None:
        args += ["-ss", f"{start:.3f}"]
    args += ["-i", str(path)]
    if dur is not None:
        args += ["-t", f"{dur:.3f}"]
    args += ["-vn", "-ac", str(channels), "-ar", str(sr), "-f", "f32le", "-"]
    r = subprocess.run(args, capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    return a.reshape(-1, channels) if channels > 1 else a


# ---------- time parsing ----------
_FNAME_PATTERNS = [
    re.compile(r"(20\d{2})(\d{2})(\d{2})[_\-T]?(\d{2})(\d{2})(\d{2})"),          # DJI_20250101123456, IMG_20250101_123456
    re.compile(r"(20\d{2})-(\d{2})-(\d{2})[ _]?(\d{2})[.\-](\d{2})[.\-](\d{2})"),  # 2025-01-01 12.34.56
]


def parse_iso(s):
    """Parse ffprobe/EXIF style timestamps. Returns (naive_local_datetime_or_utc, has_offset, offset_minutes)."""
    if not s:
        return None
    s = s.strip().replace("/", "-")
    m = re.match(r"(\d{4})[-:](\d{2})[-:](\d{2})[ T](\d{2}):(\d{2}):(\d{2})(\.\d+)?\s*(Z|[+-]\d{2}:?\d{2})?", s)
    if not m:
        return None
    y, mo, d, h, mi, se = (int(m.group(i)) for i in range(1, 7))
    try:
        t = dt.datetime(y, mo, d, h, mi, se)
    except ValueError:
        return None
    tz = m.group(8)
    if tz is None:
        return (t, False, None)
    if tz == "Z":
        return (t, True, 0)
    sign = 1 if tz[0] == "+" else -1
    hh, mm = int(tz[1:3]), int(tz[-2:])
    return (t, True, sign * (hh * 60 + mm))


def time_from_filename(name):
    for pat in _FNAME_PATTERNS:
        m = pat.search(name)
        if m:
            try:
                return dt.datetime(*(int(x) for x in m.groups()))
            except ValueError:
                pass
    return None


def fmt_tc(sec):
    sec = max(0, sec)
    return f"{int(sec // 3600):d}:{int(sec % 3600 // 60):02d}:{sec % 60:05.2f}" if sec >= 3600 else \
        f"{int(sec // 60):02d}:{sec % 60:05.2f}"
