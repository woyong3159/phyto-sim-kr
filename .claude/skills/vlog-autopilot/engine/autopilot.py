#!/usr/bin/env python3
"""Travel vlog autopilot - one command from a folder of trip footage to a finished vlog.

  python autopilot.py doctor [TRIP]                 check tools
  python autopilot.py verify                        check the engine files were copied intact
  python autopilot.py run TRIP [--minutes 15]       ingest -> analyze -> music -> plan -> draft render -> qa
  python autopilot.py final TRIP                    full-quality render of the current plan.json + qa
  python autopilot.py getmusic TRIP                 download a free BGM set (CC BY) into TRIP/music
  python autopilot.py ingest|analyze|music|plan|render|qa TRIP   single steps
Options: --minutes N  --res 1080|720|2160  --fps 30|60  --whisper small|medium|large-v3-turbo  --no-captions
         --days 1,2 (only those trip days; "all" = whole trip)  --hotwords "name1,name2,place"
Progress is also written to TRIP/_autopilot/run.log.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
sys.path.insert(0, str(ENGINE))

from vlog_autopilot import style as style_mod  # noqa: E402
from vlog_autopilot import util  # noqa: E402
from vlog_autopilot.util import read_json, workdir, write_json  # noqa: E402

MANIFEST = ENGINE / "MANIFEST.json"


def _engine_files():
    files = [ENGINE / "autopilot.py", ENGINE / "requirements.txt", ENGINE / "setup_mac.sh",
             ENGINE / "setup_windows.ps1", ENGINE / ".gitignore"]
    files += sorted((ENGINE / "vlog_autopilot").glob("*.py"))
    return files


def _digest(p):
    # line endings normalised so a copy written with CRLF still matches
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]


def manifest():
    data = {p.relative_to(ENGINE).as_posix(): _digest(p) for p in _engine_files()}
    MANIFEST.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {MANIFEST} ({len(data)} files)")


def verify():
    want = json.loads(MANIFEST.read_text(encoding="utf-8"))
    bad = [f for f, h in want.items() if not (ENGINE / f).exists() or _digest(ENGINE / f) != h]
    print("ENGINE OK" if not bad else "ENGINE MISMATCH: " + ", ".join(bad))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["doctor", "verify", "manifest", "getmusic", "run", "final", "ingest", "analyze",
                                    "music", "plan", "render", "qa"])
    ap.add_argument("trip", nargs="?")
    ap.add_argument("--minutes", type=float)
    ap.add_argument("--res", choices=["720", "1080", "1440", "2160"])
    ap.add_argument("--fps", type=int, choices=[24, 25, 30, 50, 60])
    ap.add_argument("--whisper")
    ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--days", help='trip days to edit, e.g. "1,2" or "2026-11-20,2026-11-21"; "all" resets')
    ap.add_argument("--hotwords", help="comma separated names/places that speech recognition should know")
    ap.add_argument("--draft", action="store_true", help="render/qa: fast 540p preview")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):  # never crash on a console that cannot show Korean
        try:
            stream.reconfigure(errors="replace")
        except Exception:
            pass

    if a.cmd == "doctor":
        from vlog_autopilot.doctor import doctor
        sys.exit(0 if doctor(a.trip) else 1)
    if a.cmd == "manifest":
        return manifest()
    if a.cmd == "verify":
        sys.exit(0 if verify() else 1)
    if not a.trip:
        ap.error("TRIP folder required")
    trip = Path(a.trip).resolve()
    if not trip.is_dir():
        ap.error(f"not a folder: {trip}")

    # persist command-line choices into style.json so later steps/re-renders keep them
    w = workdir(trip)
    util.LOGFILE = w / "run.log"
    util.keep_awake()
    util.log(f"=== {a.cmd} {trip.name} ===")
    over = read_json(w / "style.json", {}) or {}
    if a.minutes:
        over["target_minutes"] = a.minutes
    if a.res:
        h = int(a.res)
        over.update(height=h, width=h * 16 // 9)
    if a.fps:
        over["fps"] = a.fps
    if a.whisper:
        over["whisper_model"] = a.whisper
    if a.no_captions:
        over["captions"] = False
    if a.days:
        over["days"] = [] if a.days.strip().lower() == "all" else \
            [int(x) if x.strip().isdigit() else x.strip() for x in a.days.split(",") if x.strip()]
    if a.hotwords:
        over["hotwords"] = [x.strip() for x in a.hotwords.split(",") if x.strip()]
    write_json(w / "style.json", over)
    st = style_mod.load(trip)

    from vlog_autopilot import analyze, ingest, music, plan, qa, render
    try:
        if a.cmd == "getmusic":
            from vlog_autopilot.musicpack import fetch_music
            fetch_music(trip)
        if a.cmd in ("ingest", "run"):
            ingest.ingest(trip, st)
        if a.cmd in ("analyze", "run"):
            analyze.analyze(trip, st)
        if a.cmd in ("music", "run"):
            music.analyze_music(trip)
        if a.cmd in ("plan", "run"):
            plan.build_plan(trip, st)
        if a.cmd == "run":
            render.render(trip, st, draft=True)
            qa.qa(trip, st, draft=True)
        if a.cmd == "render":
            render.render(trip, st, draft=a.draft)
        if a.cmd == "final":
            render.render(trip, st, draft=False)
            qa.qa(trip, st, draft=False)
        if a.cmd == "qa":
            qa.qa(trip, st, draft=a.draft)
        util.log(f"=== {a.cmd} finished ===")
    except BaseException as e:
        util.log(f"=== {a.cmd} FAILED: {type(e).__name__}: {str(e)[:800]} ===")
        raise


if __name__ == "__main__":
    main()
