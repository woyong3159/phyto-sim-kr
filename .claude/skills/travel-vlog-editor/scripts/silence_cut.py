#!/usr/bin/env python3
"""Talking-clip rough cut: remove dead air (silences) from a raw clip, the way a
fast Korean travel vlog trims every pause between lines.

Writes:
  <out>.cuts.csv   kept segments (start,end,duration) - import manually or read as a guide
  <out>.mp4        (with --render) the rough-cut video, segments joined by hard cuts

usage: silence_cut.py INPUT OUT_BASENAME [--noise -35] [--min-silence 0.45]
                       [--pad 0.12] [--min-keep 0.5] [--render]

Defaults match the reference style (~0.3 s median gap between words after editing).
Raise --noise (e.g. -30) for noisy streets/cars, lower it (-40) for quiet rooms.
"""
import argparse
import csv
import os
import re
import subprocess
import tempfile


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def silences(path, noise, min_sil):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn",
                        "-af", f"silencedetect=n={noise}dB:d={min_sil}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[0-9.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    out = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else None
        out.append((max(0.0, s), e))
    return out


def keep_segments(dur, sil, pad, min_keep, merge_gap=0.25):
    segs, cur = [], 0.0
    for s, e in sil:
        if s > cur:
            segs.append([cur, s])
        cur = e if e is not None else dur
    if cur < dur:
        segs.append([cur, dur])
    segs = [[max(0.0, a - pad), min(dur, b + pad)] for a, b in segs]
    merged = []
    for a, b in segs:
        if merged and a - merged[-1][1] < merge_gap:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged if b - a >= min_keep]


def render(src, segs, out_mp4):
    with tempfile.TemporaryDirectory() as td:
        parts = []
        for i, (a, b) in enumerate(segs):
            p = os.path.join(td, f"p{i:04d}.mp4")
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                            "-i", src, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-avoid_negative_ts", "make_zero", p],
                           check=True)
            parts.append(p)
        lst = os.path.join(td, "list.txt")
        with open(lst, "w") as f:
            f.writelines(f"file '{p}'\n" for p in parts)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                        "-i", lst, "-c", "copy", out_mp4], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("out")
    ap.add_argument("--noise", type=float, default=-35, help="silence threshold in dB")
    ap.add_argument("--min-silence", type=float, default=0.45, help="shortest pause to remove (s)")
    ap.add_argument("--pad", type=float, default=0.12, help="breath kept before/after speech (s)")
    ap.add_argument("--min-keep", type=float, default=0.5, help="drop kept pieces shorter than this (s)")
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args()
    dur = duration(a.input)
    segs = keep_segments(dur, silences(a.input, a.noise, a.min_silence), a.pad, a.min_keep)
    with open(a.out + ".cuts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["start_s", "end_s", "duration_s"])
        for s, e in segs:
            w.writerow([f"{s:.3f}", f"{e:.3f}", f"{e - s:.3f}"])
    kept = sum(e - s for s, e in segs)
    print(f"input {dur:.1f}s -> kept {kept:.1f}s ({100 * kept / dur:.0f}%), {len(segs)} pieces, "
          f"avg piece {kept / max(1, len(segs)):.1f}s")
    print(f"cut list: {a.out}.cuts.csv")
    if a.render:
        render(a.input, segs, a.out + ".mp4")
        print(f"rough cut: {a.out}.mp4 ({duration(a.out + '.mp4'):.1f}s)")


if __name__ == "__main__":
    main()
