"""Environment check: what is installed, what is missing, and how to fix it."""
import importlib
import os
import platform
import shutil
import sys
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent.parent


def doctor(trip=None):
    ok, rows = True, []

    def row(name, good, detail, fix=""):
        nonlocal ok
        ok = ok and good
        rows.append((("OK " if good else "NO ") + name, detail, "" if good else fix))

    row("python>=3.9", sys.version_info >= (3, 9), sys.version.split()[0], "install Python 3.12 (setup script)")
    for mod, pipname in [("numpy", "numpy"), ("PIL", "pillow"), ("pillow_heif", "pillow-heif"),
                         ("faster_whisper", "faster-whisper")]:
        try:
            m = importlib.import_module(mod)
            row(mod, True, getattr(m, "__version__", "installed"))
        except Exception as e:
            row(mod, False, str(e)[:80], f"pip install {pipname}")
    try:
        from .util import has_filter, run, tool
        ff = tool("ffmpeg")
        ver = run([ff, "-version"], check=False).stdout.splitlines()[0]
        row("ffmpeg", True, f"{ver[:60]} ({ff})")
        for flt in ["overlay", "zoompan", "boxblur", "tpad", "eq", "fade", "colorspace", "ebur128", "alimiter"]:
            good = has_filter(flt)
            row(f"filter {flt}", good, "available" if good else "missing", "re-run the setup script (ffmpeg too old)")
        for flt, why in [("zscale", "best HDR->SDR colour (iPhone HDR video); without it a simpler conversion is used"),
                         ("drawtext", "timestamps on QA sheets only")]:
            rows.append((f"-- optional {flt}", "available" if has_filter(flt) else f"missing ({why})", ""))
        from .render import pick_encoder
        enc = pick_encoder(False)  # test-encodes with the GPU encoder before trusting it
        rows.append(("-- video encoder", f"GPU {enc[1]}" if enc else "CPU x264 (slower but fine)", ""))
    except SystemExit as e:
        row("ffmpeg", False, str(e), "run setup script")
    from .textlayer import font_file
    cap, ttl = font_file("Pretendard SemiBold"), font_file("Black Han Sans")
    row("caption font", bool(cap), cap or "none", "setup script downloads Pretendard + Black Han Sans into engine/fonts")
    if cap and "Pretendard" not in cap:
        rows.append(("-- note", "using a system font instead of Pretendard (setup script downloads it)", ""))
    if ttl and "BlackHan" not in ttl:
        rows.append(("-- note", "title font Black Han Sans missing, using " + Path(ttl).name, ""))
    from .gpu import cuda_devices, gpu_ok
    cuda = gpu_ok() if cuda_devices() else False
    if cuda_devices() and not cuda:
        rows.append(("-- GPU", "NVIDIA GPU found but CUDA libraries are missing - CPU is used "
                     "(setup script installs nvidia-cublas-cu12 / nvidia-cudnn-cu12)", ""))
    big = (os.cpu_count() or 4) >= 8
    rows.append(("-- speech model", "GPU large-v3-turbo" if cuda else
                 ("CPU large-v3-turbo (small if > 60 min of footage)" if big else "CPU small"), ""))
    rows.append(("-- machine", f"{platform.system()} {platform.machine()}, {os.cpu_count()} CPU threads", ""))
    if trip:
        free = shutil.disk_usage(trip).free / 1e9
        row("disk space", free > 15, f"{free:.0f} GB free at {trip}", "free up space (render cache needs ~2-5 GB per 10 min)")
    for name, detail, fix in rows:
        print(f"{name:<22} {detail}" + (f"\n{'':<22} fix: {fix}" if fix else ""))
    print("\nREADY" if ok else "\nNOT READY - see fixes above")
    return ok
