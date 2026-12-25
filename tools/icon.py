#!/usr/bin/env python3
"""Draw the catalog icon as a 64 px PNG: a map pin over a street, in the two
image-source colours of the default style.

Drawn for this mirror; it is not a NUS, UAL, Mapillary or KartaView logo.
stac-js rejects SVG icons, hence PNG.

    python3 tools/icon.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gs  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "catalog" / "_assets" / "icon.png"
S = 256  # drawn at 4x, saved at 64 px
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=48, fill=255)
img = Image.new("RGBA", (S, S), "#1f2a30")
d = ImageDraw.Draw(img)
# A street in perspective, with a dashed centre line.
d.polygon([(96, 60), (160, 60), (236, 250), (20, 250)], fill="#3c4a52")
for y0 in range(70, 250, 36):
    t0, t1 = (y0 - 60) / 190, (y0 + 18 - 60) / 190
    d.polygon([(128 - 2 - 4 * t0, y0), (128 + 2 + 4 * t0, y0),
               (128 + 2 + 4 * t1, y0 + 18), (128 - 2 - 4 * t1, y0 + 18)], fill="#e8e8e8")
# A map pin: KartaView purple ring, Mapillary green fill.
d.ellipse([70, 24, 186, 140], fill=gs.SOURCE_COLOURS["KartaView"])
d.polygon([(84, 108), (172, 108), (128, 196)], fill=gs.SOURCE_COLOURS["KartaView"])
d.ellipse([96, 50, 160, 114], fill=gs.SOURCE_COLOURS["Mapillary"])
out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
out.paste(img, (0, 0), mask)
OUT.parent.mkdir(parents=True, exist_ok=True)
out.resize((64, 64), Image.LANCZOS).save(OUT)
print(OUT)
