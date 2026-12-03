"""Download a ready-made BGM set into TRIP/music when the user has no songs of their own.

Tracks: Kevin MacLeod (incompetech.com), licensed under Creative Commons BY 4.0 - free to use with
credit. The mood word at the start of each file name (신남/드라이브/잔잔/감성) tells the planner where
to use it (intro and fun scenes / moving / evenings / climax and ending). A CREDITS.txt is written
next to the songs and copied to the output folder by the final render.
"""
import shutil
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

from .util import log

BASE = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/"
# (file name in TRIP/music, incompetech title, what it sounds like)
PACK = [
    ("신남_Island Meet and Greet.mp3", "Island Meet and Greet", "tropical steel drums, bright opener"),
    ("신남_Life of Riley.mp3", "Life of Riley", "happy upbeat pop"),
    ("드라이브_Tiki Bar Mixer.mp3", "Tiki Bar Mixer", "fast tropical groove for moving scenes"),
    ("드라이브_Wallpaper.mp3", "Wallpaper", "laid-back electronic groove"),
    ("잔잔_Bossa Antigua.mp3", "Bossa Antigua", "calm bossa nova for cafes and evenings"),
    ("잔잔_Carefree.mp3", "Carefree", "light and cheerful, easy background"),
    ("감성_Inspired.mp3", "Inspired", "uplifting, emotional - climax / ending"),
    ("감성_Dreamer.mp3", "Dreamer", "dreamy and warm - sunsets"),
]
CREDIT = ('"{title}" Kevin MacLeod (incompetech.com)\n'
          "Licensed under Creative Commons: By Attribution 4.0 License\n"
          "http://creativecommons.org/licenses/by/4.0/\n")


def _download(url, dst):
    tmp = dst.with_suffix(".part")
    try:
        try:
            import truststore  # use the computer's own certificate store when available
            truststore.inject_into_ssl()
        except Exception:
            pass
        req = urllib.request.Request(url, headers={"User-Agent": "vlog-autopilot"})
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f)
    except Exception as e:  # e.g. missing certificates in a bundled Python: fall back to curl
        if not shutil.which("curl"):
            raise
        log("python download failed, trying curl:", str(e)[:100])
        subprocess.run(["curl", "-fsSL", "-o", str(tmp), url], check=True)
    if tmp.stat().st_size < 100_000:
        tmp.unlink()
        raise RuntimeError("download too small")
    tmp.replace(dst)


def fetch_music(trip, only=None):
    """Download the pack into TRIP/music (skips files that are already there)."""
    mdir = Path(trip) / "music"
    mdir.mkdir(exist_ok=True)
    got, credits = [], []
    for fname, title, _ in PACK:
        if only and title not in only:
            continue
        dst = mdir / fname
        if not dst.exists():
            try:
                log("downloading BGM:", title)
                _download(BASE + urllib.parse.quote(title) + ".mp3", dst)
            except Exception as e:
                log("could not download", title, "-", str(e)[:120])
                continue
        got.append(fname)
        credits.append(CREDIT.format(title=title))
    if credits:
        (mdir / "CREDITS.txt").write_text("배경음악 출처 (Background music)\n\n" + "\n".join(credits), encoding="utf-8")
    log(f"music pack: {len(got)} songs in {mdir}")
    return got
