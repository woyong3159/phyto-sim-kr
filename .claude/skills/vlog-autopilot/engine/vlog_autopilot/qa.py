"""Quality check of the rendered vlog: contact sheets to LOOK at, plus numbers vs the reference style."""
import re
from pathlib import Path

from .util import ffmpeg, ffmpeg_stderr, ffprobe, log, read_json, workdir


def qa(trip, st, draft=False):
    trip = Path(trip).resolve()
    w = workdir(trip)
    rdir = w / ("render_draft" if draft else "render")
    info = read_json(rdir / "render_info.json")
    if not info:
        raise SystemExit("render first")
    out = w / "output" / info["output"]
    plan = read_json(w / "plan.json")
    dur = float(ffprobe(out).get("format", {}).get("duration", 0))
    qdir = w / "output" / ("qa_draft" if draft else "qa")
    qdir.mkdir(parents=True, exist_ok=True)
    for f in qdir.glob("sheet_*.jpg"):
        f.unlink()
    # contact sheets: 24 frames per sheet, one frame every ~dur/48 s (2 sheets)
    n_sheets = 2 if dur > 60 else 1
    step = dur / (24 * n_sheets)
    for s in range(n_sheets):
        t0 = s * 24 * step + step / 2
        ffmpeg(["-ss", f"{t0:.2f}", "-i", str(out), "-vf",
                f"fps=1/{step:.3f},scale=320:-2,drawtext=text='%{{pts\\:hms\\:{t0:.3f}}}':x=6:y=6:fontsize=16:"
                f"fontcolor=yellow:box=1:boxcolor=black@0.5,tile=6x4", "-frames:v", "1", str(qdir / f"sheet_{s + 1}.jpg")],
               check=False)
        if not (qdir / f"sheet_{s + 1}.jpg").exists():  # drawtext may be missing: retry without timestamps
            ffmpeg(["-ss", f"{t0:.2f}", "-i", str(out), "-vf", f"fps=1/{step:.3f},scale=320:-2,tile=6x4",
                    "-frames:v", "1", str(qdir / f"sheet_{s + 1}.jpg")], check=False)
    err = ffmpeg_stderr(["-i", str(out), "-vf", "blackdetect=d=1.0:pix_th=0.08", "-af", "ebur128", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", err)
    summ = err[err.rfind("Summary:"):]
    m = re.search(r"I:\s+(-?[0-9.]+) LUFS", summ)
    lufs = float(m.group(1)) if m else None
    items = [it for c in plan["chapters"] for it in c["items"]]
    lens = [(it["dur"] if it["type"] in ("photo", "color") else it["out"] - it["in"]) for it in items]
    talk = [l_ for it, l_ in zip(items, lens) if it["role"] == "talk"]
    caps = [c[2] for it in items for c in it.get("captions", [])]
    longcaps = [c for c in caps if len(c.replace(" ", "")) > st["max_chars"] + 2]
    report = {
        "file": str(out), "minutes": round(dur / 60, 2), "shots": len(items),
        "mean_shot_s": round(sum(lens) / len(lens), 2) if lens else 0,
        "talk_share": round(sum(talk) / sum(lens), 2) if lens else 0,
        "lufs": lufs, "captions": len(caps), "too_long_captions": longcaps[:10],
        "black_gaps": [(round(float(a), 1), round(float(b), 1)) for a, b in blacks if float(a) < dur - st["fade_out"] - 1],
    }
    lines = [f"# 검수 리포트 — {out.name}", "",
             f"- 길이 {report['minutes']}분, 컷 {report['shots']}개, 평균 컷 {report['mean_shot_s']}초 (레퍼런스 약 3–5초)",
             f"- 대화 비중 {report['talk_share'] * 100:.0f}% (레퍼런스 약 60%)",
             f"- 음량 {lufs} LUFS (목표 {st['target_lufs']})",
             f"- 자막 {len(caps)}개, 너무 긴 자막 {len(longcaps)}개",
             f"- 중간 검은 화면 {len(report['black_gaps'])}곳 {report['black_gaps'][:5]}", "",
             "장면 시트: " + ", ".join(p.name for p in sorted(qdir.glob('sheet_*.jpg')))]
    (qdir / "qa_report.md").write_text("\n".join(lines), encoding="utf-8")
    log("qa:", report)
    log("look at:", ", ".join(str(p) for p in sorted(qdir.glob("sheet_*.jpg"))))
    return report
