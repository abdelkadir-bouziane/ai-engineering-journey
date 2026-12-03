#!/usr/bin/env python3
"""Generate the ebook cover (JPEG, 1600 x 2560 pixels, the ratio Amazon recommends).

The design is typographic: a deep blue background, a light network motif that
suggests neural networks and connected systems, and large, readable title text
that stays legible as a small thumbnail in the Kindle library.

Requirements: ``pip install Pillow``. Uses DejaVu fonts when available and falls
back to Pillow's built-in font otherwise. The Arabic cover needs Pillow with
libraqm (for Arabic shaping) and the Noto Arabic fonts (``fonts-noto-core``).

    python3 make_cover.py              # English cover
    python3 make_cover.py --lang ar    # Arabic edition
"""

from __future__ import annotations

import argparse
import random
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1600, 2560
BACKGROUND_TOP = (12, 27, 51)
BACKGROUND_BOTTOM = (20, 54, 92)
ACCENT = (86, 204, 242)
TEXT = (245, 247, 250)
MUTED = (176, 196, 222)

SOURCE_ROOT = Path(__file__).resolve().parent.parent
FONT_DIRS = [Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/noto"),
             Path("/Library/Fonts"), Path("C:/Windows/Fonts")]

# Text of each edition: the title words stay in English (the book's name), the rest is translated.
EDITIONS = {
    "en": {
        "tagline": "The Complete Guide",
        "subtitle": ["Theory for Applied AI and LLM Engineers", "From Machine Learning to Production AI Systems"],
        "edition": "",
        "footer": "Companion to the 24-Week AI Engineering Master Program",
        "output": SOURCE_ROOT / "assets" / "cover.jpg",
        "copy": SOURCE_ROOT.parent.parent / "02-KINDLE-EBOOK" / "COVER" / "cover.jpg",
    },
    "ar": {
        "tagline": "الدليل الشامل",
        "subtitle": ["الأساس النظري لمهندسي الذكاء الاصطناعي", "من الأسس الرياضية إلى أنظمة الإنتاج"],
        "edition": "النسخة العربية",
        "footer": "يرافق برنامج AI Engineering Master Program",
        "output": SOURCE_ROOT / "translations" / "ar" / "assets" / "cover.jpg",
        "copy": SOURCE_ROOT.parent.parent / "02-KINDLE-EBOOK" / "COVER" / "cover-ar.jpg",
    },
}
ARABIC_TITLE_FONTS = ["NotoKufiArabic-Bold.ttf", "NotoNaskhArabic-Bold.ttf", "DejaVuSans-Bold.ttf"]
ARABIC_TEXT_FONTS = ["NotoKufiArabic-Regular.ttf", "NotoSansArabicUI-Regular.ttf", "DejaVuSans.ttf"]


def load_font(names: list[str], size: int) -> ImageFont.ImageFont:
    for directory in FONT_DIRS:
        for name in names:
            candidate = directory / name
            if candidate.exists():
                return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size=size)


def vertical_gradient(image: Image.Image) -> None:
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(BACKGROUND_TOP, BACKGROUND_BOTTOM))
        draw.line([(0, y), (WIDTH, y)], fill=color)


def network_motif(image: Image.Image) -> None:
    """Draw a layered network (input, hidden and output nodes) in the lower half."""
    rng = random.Random(42)  # Fixed seed: the cover is reproducible.
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    layers = [5, 8, 8, 6, 3]
    top, bottom = 1450, 2250
    xs = [220 + i * (WIDTH - 440) / (len(layers) - 1) for i in range(len(layers))]
    nodes = []
    for x, count in zip(xs, layers):
        step = (bottom - top) / (count + 1)
        nodes.append([(x, top + step * (j + 1)) for j in range(count)])
    for left, right in zip(nodes, nodes[1:]):
        for a in left:
            for b in right:
                alpha = rng.randint(25, 80)
                draw.line([a, b], fill=(*ACCENT, alpha), width=2)
    for layer in nodes:
        for x, y in layer:
            r = 15
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(*ACCENT, 230))
            draw.ellipse([x - r - 9, y - r - 9, x + r + 9, y + r + 9], outline=(*ACCENT, 90), width=3)
    image.alpha_composite(overlay)


def centered(draw: ImageDraw.ImageDraw, y: int, text: str, font: ImageFont.ImageFont, fill: tuple) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    width, height = box[2] - box[0], box[3] - box[1]
    draw.text(((WIDTH - width) / 2, y), text, font=font, fill=fill)
    return y + height


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the ebook cover.")
    parser.add_argument("--lang", choices=sorted(EDITIONS), default="en")
    edition = EDITIONS[parser.parse_args().lang]
    arabic = edition is EDITIONS["ar"]

    image = Image.new("RGBA", (WIDTH, HEIGHT))
    vertical_gradient(image)
    network_motif(image)
    draw = ImageDraw.Draw(image)

    title_font = load_font(["DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"], 172)
    subtitle_font = load_font(["DejaVuSans.ttf", "Arial.ttf", "arial.ttf"], 54)
    small_font = load_font(["DejaVuSans.ttf", "Arial.ttf", "arial.ttf"], 44)

    draw.rectangle([180, 330, WIDTH - 180, 342], fill=ACCENT)
    y = 470
    y = centered(draw, y, "AI", title_font, TEXT) + 60
    y = centered(draw, y, "ENGINEERING", title_font, TEXT) + 110
    if arabic:
        tagline_font = load_font(ARABIC_TITLE_FONTS, 104)
        subtitle_font = load_font(ARABIC_TEXT_FONTS, 54)
        small_font = load_font(ARABIC_TEXT_FONTS, 44)
    else:
        tagline_font = load_font(["DejaVuSerif-Italic.ttf", "DejaVuSans.ttf"], 96)
    y = centered(draw, y, edition["tagline"], tagline_font, ACCENT)
    y += 120
    for line in edition["subtitle"]:
        y = centered(draw, y, line, subtitle_font, MUTED) + 36
    if edition["edition"]:
        centered(draw, 1330, edition["edition"], small_font, ACCENT)

    draw.rectangle([180, 2330, WIDTH - 180, 2338], fill=ACCENT)
    centered(draw, 2385, edition["footer"], small_font, MUTED)

    output, copy_to = edition["output"], edition["copy"]
    output.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(output, "JPEG", quality=90, optimize=True)
    copy_to.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(output, copy_to)
    print(f"Cover written: {output}\nCopy written:  {copy_to}")


if __name__ == "__main__":
    main()
