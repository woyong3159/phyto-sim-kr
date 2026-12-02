#!/usr/bin/env python3
"""Measure the edit rhythm and audio of a LOCAL video file with ffmpeg.

Use it on a reference video the user owns/exported, or on the user's own edit
to compare it against a reference style.

Measures: cut points (ffmpeg scene score), shot-length statistics and histogram,
cuts per minute, integrated loudness (LUFS) and loudness range, silence share.

usage: local_video_stats.py VIDEO [--scene 0.30] [--json out.json]
"""
import argparse
import json
import re
import statistics as st
import subprocess


def ffmpeg_stderr(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args, capture_output=True, text=True)
    return r.stderr


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--scene", type=float, default=0.30, help="scene-change threshold 0-1 (lower = more cuts)")
    ap.add_argument("--json")
    a = ap.parse_args()
    dur = duration(a.video)

    err = ffmpeg_stderr(["-i", a.video, "-an", "-vf", f"scale=320:-2,select='gt(scene,{a.scene})',showinfo",
                         "-f", "null", "-"])
    cuts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", err)]
    bounds = [0.0] + cuts + [dur]
    shots = [b - a_ for a_, b in zip(bounds, bounds[1:]) if b - a_ > 0.04]
    res = {"duration_s": round(dur, 2), "cuts": len(cuts), "cuts_per_min": round(len(cuts) / (dur / 60), 1)}
    if shots:
        q = sorted(shots)
        res.update({"mean_shot_s": round(st.mean(shots), 2), "median_shot_s": round(st.median(shots), 2),
                    "p10_shot_s": round(q[int(0.1 * (len(q) - 1))], 2), "p90_shot_s": round(q[int(0.9 * (len(q) - 1))], 2),
                    "longest_shots": [round(x, 1) for x in sorted(shots, reverse=True)[:5]]})
        buckets = [(0, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 1e9)]
        res["shot_length_histogram"] = {f"{lo}-{hi if hi < 1e9 else '+'}s": sum(1 for s in shots if lo <= s < hi)
                                        for lo, hi in buckets}
    res["cuts_per_minute_timeline"] = [sum(1 for c in cuts if m * 60 <= c < m * 60 + 60) for m in range(int(dur // 60) + 1)]

    if has_audio(a.video):
        err = ffmpeg_stderr(["-i", a.video, "-vn", "-af", "ebur128", "-f", "null", "-"])
        summ = err[err.rfind("Summary:"):] if "Summary:" in err else err
        m = re.search(r"I:\s+(-?[0-9.]+) LUFS", summ)
        lra = re.search(r"LRA:\s+([0-9.]+) LU", summ)
        res["integrated_loudness_LUFS"] = float(m.group(1)) if m else None
        res["loudness_range_LU"] = float(lra.group(1)) if lra else None
        err = ffmpeg_stderr(["-i", a.video, "-vn", "-af", "silencedetect=n=-40dB:d=0.4", "-f", "null", "-"])
        sil = sum(float(x) for x in re.findall(r"silence_duration: ([0-9.]+)", err))
        res["silence_share_pct"] = round(100 * sil / dur, 1)
    res["cut_times_s"] = [round(c, 2) for c in cuts]
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "cut_times_s"}, indent=1))


if __name__ == "__main__":
    main()
