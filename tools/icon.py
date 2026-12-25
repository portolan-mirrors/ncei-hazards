#!/usr/bin/env python3
"""Draw the catalog icon as a 64 px PNG: a seismogram trace over a breaking wave.

Drawn for this mirror; it is not a NOAA or NCEI logo. stac-js rejects SVG
icons, hence PNG.

    python3 tools/icon.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "catalog" / "_assets" / "icon.png"
S = 256  # drawn at 4x, saved at 64 px
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=48, fill=255)
bg = Image.new("RGBA", (S, S), "#0b3954")
img.paste(bg, (0, 0), mask)
d = ImageDraw.Draw(img)
# The sea: a swell below the midline.
sea = [(0, S)]
for x in range(0, S + 1, 4):
    sea.append((x, 178 + 14 * math.sin(x / S * 2 * math.pi * 1.5)))
sea.append((S, S))
d.polygon(sea, fill="#2a9df4")
# The seismogram: a calm trace, a burst, a decay.
pts = []
for x in range(18, S - 17, 3):
    t = (x - 18) / (S - 36)
    amp = 70 * math.exp(-((t - 0.42) / 0.12) ** 2)
    pts.append((x, 104 + amp * math.sin(t * 60)))
d.line(pts, fill="#ffbf46", width=10, joint="curve")
clip = Image.new("RGBA", (S, S), (0, 0, 0, 0))
clip.paste(img, (0, 0), mask)
OUT.parent.mkdir(parents=True, exist_ok=True)
clip.resize((64, 64), Image.LANCZOS).save(OUT)
print(OUT)
