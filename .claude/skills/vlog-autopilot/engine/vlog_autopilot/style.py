"""Editing style parameters, derived from the reference analysis
(곽튜브 대만 로드트립 편). Override any key with <trip>/_autopilot/style.json."""
import copy
from pathlib import Path

from .util import read_json

DEFAULT = {
    # ---- output ----
    "width": 1920, "height": 1080, "fps": 30,
    "crf": 19, "preset": "medium",
    "target_lufs": -14.0,
    # ---- length ----
    "target_minutes": None,          # None = auto: 12% of raw footage, clamped below
    "auto_ratio": 0.12, "min_minutes": 4, "max_minutes": 30,
    # ---- rhythm (reference: talk cuts 2-4 s, 60% speech, montage 6-13 s, big montage 20-30 s) ----
    "jumpcut_pause": 0.45,           # pauses longer than this inside speech are removed
    "pad_before": 0.15, "pad_after": 0.22,
    "min_piece": 0.6,
    "max_talk_piece": 14.0,
    "group_gap": 1.4,                # speech segments closer than this form one exchange
    "chapter_gap_min": 75,           # new chapter when nothing was shot for this many minutes
    "chapter_km": 8,                 # ...or moved this far with >= 20 min gap (needs GPS)
    "montage_first": 9.0, "montage_chapter": 7.0, "montage_climax": 22.0, "montage_outro": 16.0,
    "cold_open_max": 10.0, "cold_open_pieces": 3,
    "title_dur": 3.5,
    "shot_min": 1.6, "shot_max": 3.2, "photo_dur": 2.8,
    "fade_out": 2.0,
    # ---- picture ----
    "saturation": 1.07, "contrast": 1.03,
    "vertical_fill": "blur",         # blur background for 9:16 clips
    "hdr_tonemap": True,
    # ---- captions (reference: bottom 1 line, white sans on ~65% black box) ----
    "captions": True,
    "max_chars": 16,
    "font": "Pretendard SemiBold", "font_size": 44, "box_opacity": 0.65, "margin_v": 86,
    "title_font": "Black Han Sans", "title_size": 110,
    "note_dur": 2.2,
    # friends' names / nicknames and places: helps speech recognition spell them right
    # (changing these re-runs speech recognition on the next analyze)
    "hotwords": [],
    # edit only some trip days, e.g. [1, 2] or ["2026-11-20", "2026-11-21"]; [] = whole trip
    "days": [],
    # ---- audio ----
    "dialog_rms_db": -20.0, "dialog_max_gain_db": 12.0,
    "music_gain_talk": 0.13,          # ~ -18 dB under speech
    "music_gain_montage": 0.95,
    "orig_gain_montage": 0.30,       # keep a bit of natural sound in montages
    "music_ramp": 0.35,
    # ---- speech recognition ----
    "whisper_model": "auto",          # auto: large-v3-turbo on CUDA, small on CPU
    "language": "ko",
}


def load(trip):
    s = copy.deepcopy(DEFAULT)
    over = read_json(Path(trip) / "_autopilot" / "style.json", {}) or {}
    s.update(over)
    return s
