"""Add part labels to renders/exploded_view.png.

Run after exploded_view.py: uv run --no-project --with pillow python scripts/label_exploded_view.py
"""
import json
import os

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
labels = json.load(open(f"{ROOT}/renders/.exploded_labels.json"))
im = Image.open(f"{ROOT}/renders/exploded_view.png").convert("RGB")
d = ImageDraw.Draw(im)
bold = f"{ROOT}/cad/fonts/NotoSansDisplay-Bold.ttf"
big, small, num = (ImageFont.truetype(bold, s) for s in (34, 23, 27))
INK, GREY, RED = (30, 34, 40), (95, 102, 112), (200, 70, 25)
W, R = im.width, 25
for n, name, note, side, (x, y) in labels:
    left = side == "L"
    width = max(d.textlength(name, big), d.textlength(note, small))
    tx = 40 if left else W - 40 - 330
    cx = tx + R
    end = tx + 2 * R + 14 + width + 12 if left else tx - 10
    d.line([(x, y), (end, y)], fill=INK, width=3)
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=RED)
    d.ellipse([cx - R, y - R, cx + R, y + R], fill=RED)
    d.text((cx, y), n, font=num, fill="white", anchor="mm")
    t = tx + 2 * R + 14
    d.text((t, y - (14 if note else 0)), name, font=big, fill=INK, anchor="lm")
    if note:
        d.text((t, y + 19), note, font=small, fill=GREY, anchor="lm")
# Trim empty space above and below.
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, max(0, box[1] - 60), W, min(im.height, box[3] + 60)))
im.save(f"{ROOT}/renders/exploded_view_labelled.png")
