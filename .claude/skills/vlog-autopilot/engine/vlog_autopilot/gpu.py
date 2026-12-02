"""NVIDIA GPU check for the speech model.

A missing CUDA/cuDNN library can crash the whole process instead of raising an error, so the GPU
is tested once in a separate process (tiny model, 2 s of noise) and the answer is cached.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent.parent
CACHE = ENGINE_DIR / "gpu_check.json"


def add_cuda_dll_dirs():
    """Windows: make pip-installed CUDA libraries (nvidia-cublas-cu12, nvidia-cudnn-cu12) findable."""
    if sys.platform != "win32":
        return
    import site
    roots = list(site.getsitepackages()) + [site.getusersitepackages()]
    for sp in roots:
        for b in (Path(sp) / "nvidia").glob("*/bin"):
            try:
                os.add_dll_directory(str(b))
            except OSError:
                pass
            os.environ["PATH"] = str(b) + os.pathsep + os.environ.get("PATH", "")


def cuda_devices():
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count()
    except Exception:
        return 0


def gpu_ok():
    if not cuda_devices():
        return False
    try:
        import ctranslate2
        ver = ctranslate2.__version__
    except Exception:
        ver = "?"
    try:
        c = json.loads(CACHE.read_text(encoding="utf-8"))
        if c.get("ctranslate2") == ver:
            return bool(c.get("ok"))
    except Exception:
        pass
    code = (f"import sys; sys.path.insert(0, {str(ENGINE_DIR)!r}); "
            "from vlog_autopilot.gpu import add_cuda_dll_dirs; add_cuda_dll_dirs(); "
            "import numpy as np; from faster_whisper import WhisperModel; "
            "m = WhisperModel('tiny', device='cuda', compute_type='float16'); "
            "segs, _ = m.transcribe(np.random.default_rng(0).normal(0, 0.01, 32000).astype(np.float32), "
            "vad_filter=False); list(segs); print('GPU_OK')")
    try:
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=900)
        ok = "GPU_OK" in (r.stdout or "")
        why = "" if ok else (r.stderr or "")[-300:]
    except Exception as e:
        ok, why = False, str(e)
    try:
        CACHE.write_text(json.dumps({"ctranslate2": ver, "ok": ok, "why": why}), encoding="utf-8")
    except Exception:
        pass
    return ok
