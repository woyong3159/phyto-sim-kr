"""On-screen text (captions, [notes], title, info cards) drawn with Pillow as transparent PNGs.

The renderer overlays them per segment with ffmpeg's built-in `overlay` filter, so the look is
identical on Windows/Mac/Linux and no special ffmpeg build (libass/freetype) is needed.
Reference style: white sans-serif on a 65% black box, one line, bottom centre.
"""
import hashlib
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ENGINE_DIR = Path(__file__).resolve().parent.parent
SYSTEM_FONTS = {
    "win32": ["C:/Windows/Fonts/malgunbd.ttf", "C:/Windows/Fonts/malgun.ttf"],
    "darwin": ["/System/Library/Fonts/AppleSDGothicNeo.ttc", "/Library/Fonts/AppleGothic.ttf",
               "/System/Library/Fonts/Supplemental/AppleGothic.ttf"],
    "linux": ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
              "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
              "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"],
}
_FONT_CACHE = {}
FADES = {"note": (0.2, 0.2), "title": (0.3, 0.4), "sub": (0.5, 0.4), "card": (0.25, 0.25), "cardsub": (0.25, 0.25)}


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def font_file(name):
    """Find a font by family name in engine/fonts (e.g. 'Pretendard SemiBold' -> Pretendard-SemiBold.otf),
    else a Korean system font."""
    key = _norm(name)
    files = sorted((ENGINE_DIR / "fonts").glob("*.[ot]t[fc]"))
    for f in files:
        if _norm(f.stem) == key:
            return str(f)
    for f in files:
        if _norm(f.stem).startswith(key) or key.startswith(_norm(f.stem)):
            return str(f)
    plat = "win32" if sys.platform.startswith("win") else ("darwin" if sys.platform == "darwin" else "linux")
    for p in SYSTEM_FONTS[plat]:
        if Path(p).exists():
            return p
    return None


def _font(name, size):
    k = (name, size)
    if k not in _FONT_CACHE:
        f = font_file(name)
        _FONT_CACHE[k] = ImageFont.truetype(f, size) if f else ImageFont.load_default()
    return _FONT_CACHE[k]


def _boxed(text, font, color, pad_x, pad_y, opacity):
    """White text on a translucent black box (ASS BorderStyle 3 look). Returns RGBA image."""
    lines = str(text).replace("\\N", "\n").split("\n")
    asc, desc = font.getmetrics()
    lh = asc + desc
    widths = [font.getlength(ln) for ln in lines]
    w = int(max(widths) + 2 * pad_x)
    h = int(lh * len(lines) + 2 * pad_y)
    im = Image.new("RGBA", (w, h), (0, 0, 0, round(255 * opacity)))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text(((w - widths[i]) / 2, pad_y + i * lh), ln, font=font, fill=color)
    return im


def _outlined(text, font, stroke, shadow, color=(255, 255, 255, 255)):
    """Big title look: white fill, black outline, soft drop shadow."""
    lines = str(text).replace("\\N", "\n").split("\n")
    asc, desc = font.getmetrics()
    lh = asc + desc
    widths = [font.getlength(ln) for ln in lines]
    m = stroke + shadow * 3 + 4
    w, h = int(max(widths) + 2 * m), int(lh * len(lines) + 2 * m)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for i, ln in enumerate(lines):
        ds.text(((w - widths[i]) / 2 + shadow, m + i * lh + shadow), ln, font=font, fill=(0, 0, 0, 110),
                stroke_width=stroke, stroke_fill=(0, 0, 0, 110))
    if shadow:
        sh = sh.filter(ImageFilter.GaussianBlur(max(1, shadow)))
    d = ImageDraw.Draw(sh)
    for i, ln in enumerate(lines):
        d.text(((w - widths[i]) / 2, m + i * lh), ln, font=font, fill=color, stroke_width=stroke,
               stroke_fill=(0, 0, 0, 255))
    return sh


def render_text(kind, text, st, W, H):
    """-> (RGBA image, x, y) placed on a W x H frame."""
    k = H / 1080
    fs = round(st["font_size"] * k)
    if kind in ("talk", "note"):
        im = _boxed(text, _font(st["font"], fs), (255, 255, 255, 255), round(14 * k), round(7 * k), st["box_opacity"])
        return im, (W - im.width) // 2, H - round(st["margin_v"] * k) - im.height + round(7 * k)
    if kind == "title":
        im = _outlined(text, _font(st["title_font"], round(st["title_size"] * k)), round(6 * k), round(4 * k))
        return im, (W - im.width) // 2, int(H * 0.46) - im.height // 2
    if kind == "sub":
        im = _outlined(text, _font(st["font"], round(fs * 1.05)), round(3 * k), round(2 * k))
        return im, (W - im.width) // 2, int(H * 0.60) - im.height // 2
    if kind == "card":
        im = _boxed(text, _font(st["font"], round(fs * 1.35)), (255, 255, 255, 255), round(18 * k), round(10 * k),
                    st["box_opacity"])
        return im, int(W * 0.95) - im.width, int(H * 0.40) - im.height // 2
    if kind == "cardsub":
        im = _boxed(text, _font(st["font"], round(fs * 0.9)), (230, 230, 230, 255), round(14 * k), round(7 * k),
                    st["box_opacity"])
        return im, int(W * 0.95) - im.width, int(H * 0.40) + round(fs * 1.35)
    raise ValueError(kind)


def text_png(kind, text, st, W, H, cache_dir):
    """Cached PNG for one text element. -> (path, x, y)"""
    sig = [kind, text, W, H, st["font"], st["font_size"], st["title_font"], st["title_size"], st["box_opacity"],
           st["margin_v"], font_file(st["font"]), font_file(st["title_font"])]
    h = hashlib.sha1(repr(sig).encode("utf-8")).hexdigest()[:16]
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    meta = cache_dir / f"{h}.txt"
    png = cache_dir / f"{h}.png"
    if png.exists() and meta.exists():
        x, y = map(int, meta.read_text().split())
        return png, x, y
    im, x, y = render_text(kind, text, st, W, H)
    # keep the element inside the frame
    x = max(0, min(x, W - im.width))
    y = max(0, min(y, H - im.height))
    if im.width > W or im.height > H:
        im = im.crop((0, 0, min(im.width, W), min(im.height, H)))
    im.save(png)
    meta.write_text(f"{x} {y}")
    return png, x, y


def pieces_for_item(events, t0, t1):
    """Split timeline events onto one shot [t0, t1): -> [(kind, text, rel_start, rel_end, fade_in, fade_out)]."""
    out = []
    for e in events:
        s, en = e["start"], e["end"]
        if en <= t0 or s >= t1 or en - s <= 0.05:
            continue
        rs, re_ = max(s, t0) - t0, min(en, t1) - t0
        if re_ - rs < 0.04:
            continue
        fi, fo = FADES.get(e["kind"], (0.0, 0.0))
        out.append((e["kind"], e["text"], round(rs, 3), round(re_, 3),
                    fi if s >= t0 - 1e-6 else 0.0, fo if en <= t1 + 1e-6 else 0.0))
    return out
