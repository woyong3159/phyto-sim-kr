#!/usr/bin/env python3
"""Measure the look of a video from YouTube storyboard sprites (seek-bar previews).

Input: the folder written by fetch_reference.py (sb/sprite_*.jpg + sb/sb_info.json).
Output: colour/brightness statistics, a picture-change-rate estimate, fade candidates,
and enlarged contact sheets you can open and LOOK at (subtitle style, framing, graphics).

The previews are sampled every ~2-10 s, so they cannot see individual cuts.
The change rate is reported as P(picture clearly different after one interval);
treat any shot-length number derived from it as a rough bound, never as a measurement.

usage: storyboard_stats.py REFDIR [--sheets 6]
"""
import argparse
import json
import math
import os

import numpy as np
from PIL import Image


def frames_from(refdir):
    info = json.load(open(os.path.join(refdir, "sb", "sb_info.json")))
    w, h, rows, cols = info["width"], info["height"], info["rows"], info["columns"]
    per = rows * cols
    n = int(info["duration_s"] // info["interval_s"])
    frames = []
    for i in range(n):
        s, k = divmod(i, per)
        r, c = divmod(k, cols)
        p = os.path.join(refdir, "sb", f"sprite_{s:03d}.jpg")
        if not os.path.exists(p):
            break
        im = Image.open(p).convert("RGB")
        frames.append(im.crop((c * w, r * h, c * w + w, r * h + h)))
    return info, frames


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("refdir")
    ap.add_argument("--sheets", type=int, default=6, help="number of enlarged contact sheets to write")
    a = ap.parse_args()
    info, frames = frames_from(a.refdir)
    dt = info["interval_s"]
    out_dir = os.path.join(a.refdir, "look")
    os.makedirs(out_dir, exist_ok=True)

    stats = []
    small, hists = [], []
    for im in frames:
        arr = np.asarray(im, dtype=np.float32)
        hsv = np.asarray(im.convert("HSV"), dtype=np.float32)
        lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        stats.append(dict(lum=float(lum.mean()), contrast=float(lum.std()), sat=float(hsv[..., 1].mean() / 255),
                          warm=float(arr[..., 0].mean() - arr[..., 2].mean()),
                          black=float((lum < 16).mean()), white=float((lum > 240).mean())))
        small.append(np.asarray(im.convert("L").resize((40, 22)), dtype=np.float32))
        H, _ = np.histogramdd(hsv[..., :2].reshape(-1, 2), bins=(12, 6), range=((0, 256), (0, 256)))
        hists.append(H.ravel() / H.sum())

    res = {"frames": len(frames), "interval_s": round(dt, 2)}
    for k in ["lum", "contrast", "sat", "warm", "black", "white"]:
        v = np.array([s[k] for s in stats])
        res[k] = {"median": round(float(np.median(v)), 3), "p10": round(float(np.percentile(v, 10)), 3),
                  "p90": round(float(np.percentile(v, 90)), 3)}
    pix = np.array([np.abs(small[i] - small[i + 1]).mean() / 255 for i in range(len(frames) - 1)])
    hd = np.array([0.5 * np.abs(hists[i] - hists[i + 1]).sum() for i in range(len(frames) - 1)])
    changed = ((pix > 0.10) | (hd > 0.30)).mean()
    res["p_picture_changed_per_interval"] = round(float(changed), 2)
    res["p_location_changed_per_interval"] = round(float((hd > 0.5).mean()), 2)
    res["p_static_pairs"] = round(float(((pix < 0.05) & (hd < 0.12)).mean()), 3)
    lam = -math.log(max(1e-6, 1 - changed)) / dt
    res["note_shot_length"] = (f"If every picture change were a cut, mean shot length would be {1 / lam:.1f}s. "
                               "Camera motion inflates changes and same-angle jump cuts hide them, so this is "
                               "only a rough bound; at P>0.9 it just says 'changes constantly'.")
    lum = np.array([s["lum"] for s in stats])
    res["dark_frames_at_s"] = [round(i * dt) for i in np.where(lum < 30)[0].tolist()]
    res["bright_flash_at_s"] = [round(i * dt) for i in np.where(lum > 215)[0].tolist()]
    seg = max(1, len(frames) // 8)
    res["colour_by_part"] = [{"from_min": round(i * dt / 60, 1),
                              "lum": round(float(np.mean([s["lum"] for s in stats[i:i + seg]])), 1),
                              "sat": round(float(np.mean([s["sat"] for s in stats[i:i + seg]])), 3),
                              "warm": round(float(np.mean([s["warm"] for s in stats[i:i + seg]])), 1)}
                             for i in range(0, len(frames), seg)]

    # enlarged contact sheets (3x3 at 3x scale) spread across the runtime
    w, h = frames[0].size
    picks = np.linspace(0, len(frames) - 1, a.sheets * 9).astype(int)
    for s in range(a.sheets):
        sheet = Image.new("RGB", (3 * w * 3, 3 * h * 3), "white")
        for j, idx in enumerate(picks[s * 9:(s + 1) * 9]):
            sheet.paste(frames[idx].resize((w * 3, h * 3), Image.LANCZOS), ((j % 3) * w * 3, (j // 3) * h * 3))
        sheet.save(os.path.join(out_dir, f"sheet_{s + 1}.png"))
    # bottom-band strip for subtitle style
    strip = Image.new("RGB", (w * 4, int(h * 0.35) * 4 * 6), "white")
    for j, idx in enumerate(np.linspace(0, len(frames) - 1, 6).astype(int)):
        band = frames[idx].crop((0, int(h * 0.65), w, h)).resize((w * 4, int(h * 0.35) * 4), Image.LANCZOS)
        strip.paste(band, (0, j * int(h * 0.35) * 4))
    strip.save(os.path.join(out_dir, "subtitle_band.png"))

    json.dump({"summary": res, "per_frame": stats}, open(os.path.join(out_dir, "look.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
    print(f"\nopen and look at: {out_dir}/sheet_*.png and {out_dir}/subtitle_band.png")


if __name__ == "__main__":
    main()
