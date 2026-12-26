#!/usr/bin/env python3
"""Generate 5-6 clickbait 16:9 YouTube thumbnails (1280x720) with the user's Minecraft skin renders.

Made by sleto (mc-animation-sleto).

Usage:
  python thumbnails/make_thumbnails.py --config thumbs.json --out final_thumbs/

thumbs.json:
{
  "font": "optional/path/to/BoldFont.ttf",
  "variants": [
    {"preset": "shock_red",    "image": "frames/hero_shock.png", "title": "YE KYA HUA?!", "badge": "DON'T TRY"},
    {"preset": "secret_gold",  "image": "frames/hero_point.png", "title": "ASLI RAAZ!",   "badge": "SECRET"},
    {"preset": "versus_split", "image": "frames/hero_face.png",  "title": "IMPOSSIBLE!",  "badge": "99% FAIL"},
    {"preset": "dark_horror",  "image": "frames/hero_cave.png",  "title": "RAAT KA DAR",  "badge": "SCARY"},
    {"preset": "neon_hype",    "image": "frames/hero_hero.png",  "title": "ENDGAME!",     "badge": "INSANE"},
    {"preset": "story_epic",   "image": "frames/hero_wide.png",  "title": "THE TRUTH",    "badge": "MOVIE"}
  ]
}
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


PRESETS_FILE = Path(__file__).resolve().parent / "presets.json"


def find_bold_font(custom_path: str | None = None, size: int = 112):
    candidates = []
    if custom_path:
        candidates.append(Path(custom_path))
    candidates += [
        Path("C:/Windows/Fonts/impact.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("/System/Library/Fonts/Supplemental/Impact.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def crop_cover(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - w) // 2, (nh - h) // 2
    return im.crop((x0, y0, x0 + w, y0 + h))


def add_vignette_and_glow(im: Image.Image, accent, strength: float = 0.5) -> Image.Image:
    w, h = im.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # Soft accent edge glow along left/right borders
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rectangle([0, 0, w, h], outline=(accent[0], accent[1], accent[2], 190), width=26)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=38))
    # Dark edge vignette for text readability
    for i in range(6):
        alpha = int(strength * 255 * (i + 1) / 14)
        pad = int((6 - i) * 38)
        d.rectangle([0, 0, w, h], outline=(0, 0, 0, alpha), width=pad)
    out = Image.alpha_composite(im.convert("RGBA"), glow)
    out = Image.alpha_composite(out, overlay)
    return out


def draw_text_outlined(draw: ImageDraw.ImageDraw, xy, text: str, font, fill, outline, stroke_width=10):
    draw.text(xy, text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=outline)


def render_variant(v: dict, preset: dict, size, custom_font: str | None, out_path: Path):
    w, h = size
    base = crop_cover(Image.open(v["image"]), w, h)
    # Punchy clickbait color grade (brighter, higher contrast & saturation)
    base = ImageEnhance.Color(base).enhance(1.38)
    base = ImageEnhance.Contrast(base).enhance(1.22)
    base = ImageEnhance.Sharpness(base).enhance(1.35)

    accent = tuple(preset["accent"])
    text_col = tuple(preset["text_color"])
    outline_col = tuple(preset["outline_color"])
    canvas = add_vignette_and_glow(base, accent, float(preset.get("vignette", 0.5)))

    draw = ImageDraw.Draw(canvas)
    title = v["title"].strip()
    font_size = int(v.get("font_size", 118))
    font = find_bold_font(custom_font, font_size)
    while font_size > 58:
        bbox = draw.textbbox((0, 0), title, font=font, stroke_width=10)
        if (bbox[2] - bbox[0]) <= w - 120:
            break
        font_size -= 8
        font = find_bold_font(custom_font, font_size)

    bbox = draw.textbbox((0, 0), title, font=font, stroke_width=10)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pos = preset.get("position", "left")
    if pos == "top":
        tx, ty = (w - tw) // 2, 46
    elif pos == "bottom":
        tx, ty = (w - tw) // 2, h - th - 58
    elif pos == "top_left":
        tx, ty = 58, 52
    elif pos == "bottom_left":
        tx, ty = 58, h - th - 58
    else:  # left center
        tx, ty = 58, (h - th) // 2 - 20

    # Slight dark backing bar behind title for extreme legibility
    pad_x, pad_y = 26, 14
    bar = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    bd.rounded_rectangle([tx - pad_x, ty - pad_y, tx + tw + pad_x, ty + th + pad_y + 10], radius=22, fill=(0, 0, 0, 120))
    canvas = Image.alpha_composite(canvas, bar)
    draw = ImageDraw.Draw(canvas)

    draw_text_outlined(draw, (tx, ty), title, font, text_col, outline_col, stroke_width=11)

    # Corner clickbait badge
    badge = v.get("badge") or preset.get("badge")
    if badge:
        bf = find_bold_font(custom_font, 46)
        bb = draw.textbbox((0, 0), badge, font=bf)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        bx, by = w - bw - 82, 42
        draw.rounded_rectangle([bx - 22, by - 12, bx + bw + 22, by + bh + 18], radius=16, fill=accent, outline=(255, 255, 255), width=4)
        draw_text_outlined(draw, (bx, by), badge, bf, (255, 255, 255), (15, 15, 15), stroke_width=4)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=95)
    print(f"Saved thumbnail: {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cfg_path = Path(args.config).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    pdata = json.loads(PRESETS_FILE.read_text(encoding="utf-8"))
    presets = {p["id"]: p for p in pdata["presets"]}
    size = tuple(pdata.get("size", [1280, 720]))
    out_dir = Path(args.out).resolve()
    base = cfg_path.parent
    custom_font = cfg.get("font")

    for idx, v in enumerate(cfg["variants"], start=1):
        pid = v.get("preset", "shock_red")
        if pid not in presets:
            raise SystemExit(f"Unknown thumbnail preset '{pid}'")
        img_p = Path(v["image"])
        if not img_p.is_absolute():
            img_p = (base / img_p).resolve()
        if not img_p.exists():
            raise SystemExit(f"Thumbnail base frame missing: {img_p}")
        render_variant({**v, "image": str(img_p)}, presets[pid], size, custom_font, out_dir / f"thumb_{idx:02d}_{pid}.jpg")


if __name__ == "__main__":
    main()
