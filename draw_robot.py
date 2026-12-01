#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam — make.fun entry.

Draws one square PNG (1024x1024) of the cutest tiny robot buddy holding a
cup of coffee, using Pillow only (no network, no randomness).

Deterministic: the same input always produces the same PNG bytes.
Run:  python3 draw_robot.py [output_path]      (default: /output/entry.png)
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024          # final canvas, square
SS = 2               # supersample factor for smooth edges
W = SIZE * SS        # working canvas

# ---- warm cozy palette -------------------------------------------------
CREAM_TOP = (255, 233, 201)
CREAM_BOT = (255, 214, 163)
GLOW = (255, 248, 230)
TABLE = (217, 154, 91)
TABLE_DARK = (196, 132, 70)
TABLE_LINE = (178, 118, 58)
TEAL = (121, 199, 184)        # robot body
TEAL_DARK = (62, 140, 125)    # outlines / details
TEAL_DEEP = (46, 110, 97)
FACE = (255, 246, 230)        # face screen / belly panel
INK = (46, 58, 58)            # eyes
AMBER = (255, 178, 74)        # antenna tip
AMBER_DARK = (230, 148, 38)
CUP = (226, 114, 91)          # terracotta coffee cup
CUP_DARK = (180, 80, 58)
COFFEE = (90, 58, 40)
BLUSH = (255, 158, 138)
HEART = (255, 120, 110)


def s(v):
    """Scale a 1024-space coordinate to the working canvas."""
    return int(round(v * SS))


def rr(draw, box, radius, **kw):
    draw.rounded_rectangle([s(box[0]), s(box[1]), s(box[2]), s(box[3])],
                           radius=s(radius), **kw)


def ell(draw, box, **kw):
    draw.ellipse([s(box[0]), s(box[1]), s(box[2]), s(box[3])], **kw)


def line(draw, pts, width, **kw):
    draw.line([(s(x), s(y)) for x, y in pts], width=s(width), **kw)


def round_line(draw, pts, width, fill):
    """A polyline with round caps and round joins."""
    line(draw, pts, width, fill=fill, joint="curve")
    r = s(width) / 2
    for x, y in (pts[0], pts[-1]):
        draw.ellipse([s(x) - r, s(y) - r, s(x) + r, s(y) + r], fill=fill)


def heart(draw, cx, cy, size, fill):
    """A small heart centred at (cx, cy), `size` = half-width."""
    r = size * 0.62
    ell(draw, (cx - size, cy - size * 0.55, cx - size + 2 * r, cy - size * 0.55 + 2 * r), fill=fill)
    ell(draw, (cx + size - 2 * r, cy - size * 0.55, cx + size, cy - size * 0.55 + 2 * r), fill=fill)
    draw.polygon([(s(cx - size), s(cy - size * 0.1)),
                  (s(cx + size), s(cy - size * 0.1)),
                  (s(cx), s(cy + size))], fill=fill)


def sparkle(draw, cx, cy, size, fill):
    """A 4-point star sparkle."""
    k = 0.22
    pts = [(cx, cy - size), (cx + size * k, cy - size * k),
           (cx + size, cy), (cx + size * k, cy + size * k),
           (cx, cy + size), (cx - size * k, cy + size * k),
           (cx - size, cy), (cx - size * k, cy - size * k)]
    draw.polygon([(s(x), s(y)) for x, y in pts], fill=fill)


def steam_curve(draw, cx, y_top, y_bot, phase, width, fill):
    """A wavy vertical steam curl."""
    pts = []
    y = y_bot
    while y >= y_top:
        t = (y_bot - y) / 34.0
        x = cx + 22 * math.sin(t + phase)
        pts.append((x, y))
        y -= 5
    round_line(draw, pts, width, fill)


def coffee_bean(draw, cx, cy, rx, ry, angle_deg):
    """One coffee bean, drawn on a small layer so it can be rotated."""
    layer = Image.new("RGBA", (s(rx * 4), s(ry * 4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([s(rx), s(ry), s(3 * rx), s(3 * ry)], fill=(107, 66, 38, 255))
    # centre crease
    pts = []
    for i in range(21):
        t = i / 20.0
        x = rx + 2 * rx * t
        y = 2 * ry + 0.35 * ry * math.sin(t * math.pi)
        pts.append((x, y))
    d.line([(s(x), s(y)) for x, y in pts], fill=(60, 36, 20, 255), width=s(4))
    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, center=(s(2 * rx), s(2 * ry)))
    draw._image.alpha_composite(layer, (s(cx - 2 * rx), s(cy - 2 * ry)))


def build():
    img = Image.new("RGB", (W, W))
    # --- background: warm vertical gradient ---
    top = Image.new("RGB", (1, W), CREAM_TOP)
    bot = Image.new("RGB", (1, W), CREAM_BOT)
    grad = Image.new("RGB", (1, W))
    for y in range(W):
        t = y / (W - 1)
        grad.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(CREAM_TOP, CREAM_BOT)))
    img = grad.resize((W, W))

    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # --- soft glow behind the robot ---
    for r, a in ((430, 26), (360, 34), (290, 44), (220, 56)):
        ell(d, (512 - r, 500 - r, 512 + r, 500 + r), fill=GLOW + (a,))
    # faint bokeh dots
    for (x, y, r, a) in ((180, 210, 26, 40), (850, 180, 20, 36), (880, 420, 30, 30),
                         (140, 470, 18, 34), (800, 700, 22, 26), (210, 660, 16, 30)):
        ell(d, (x - r, y - r, x + r, y + r), fill=(255, 255, 255, a))

    # --- wooden table ---
    rr(d, (0, 800, 1024, 1030), 0, fill=TABLE + (255,))
    d.rectangle([s(0), s(800), s(1024), s(812)], fill=TABLE_DARK + (255,))
    line(d, [(60, 880), (964, 880)], 4, fill=TABLE_LINE + (110,))
    line(d, [(40, 950), (984, 950)], 4, fill=TABLE_LINE + (90,))

    # --- soft shadow under the robot ---
    ell(d, (352, 812, 672, 862), fill=(120, 70, 30, 70))

    # --- robot feet ---
    rr(d, (408, 776, 488, 846), 26, fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(6))
    rr(d, (536, 776, 616, 846), 26, fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(6))

    # --- body ---
    rr(d, (352, 520, 672, 812), 110, fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(6))
    # belly panel
    rr(d, (412, 600, 612, 792), 60, fill=FACE + (255,))

    # --- head ---
    rr(d, (322, 240, 702, 545), 120, fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(6))
    # face screen
    rr(d, (362, 292, 662, 512), 80, fill=FACE + (255,))
    # ears
    ell(d, (292, 372, 340, 420), fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(5))
    ell(d, (684, 372, 732, 420), fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(5))
    ell(d, (304, 384, 328, 408), fill=AMBER + (255,))
    ell(d, (696, 384, 720, 408), fill=AMBER + (255,))

    # --- antenna with glowing tip ---
    line(d, [(512, 246), (512, 176)], 10, fill=TEAL_DARK + (255,))
    ell(d, (484, 128, 540, 184), fill=AMBER + (255,), outline=AMBER_DARK + (255,), width=s(5))
    ell(d, (496, 138, 516, 158), fill=(255, 255, 255, 220))

    # --- face: big expressive eyes ---
    for cx in (455, 569):
        ell(d, (cx - 42, 350, cx + 42, 452), fill=INK + (255,))
        ell(d, (cx - 26, 362, cx + 6, 394), fill=(255, 255, 255, 255))
        ell(d, (cx + 12, 408, cx + 30, 426), fill=(255, 255, 255, 200))
        # little lashes
        line(d, [(cx - 34, 356), (cx - 48, 340)], 5, fill=INK + (255,))
        line(d, [(cx - 8, 348), (cx - 12, 328)], 5, fill=INK + (255,))
    # smile
    smile = []
    for i in range(25):
        t = math.radians(25 + i * (130 / 24.0))
        smile.append((512 + 46 * math.cos(t), 428 + 44 * math.sin(t)))
    round_line(d, smile, 9, INK + (255,))
    # blush
    ell(d, (372, 448, 424, 478), fill=BLUSH + (200,))
    ell(d, (600, 448, 652, 478), fill=BLUSH + (200,))

    # --- arms reaching forward to the cup (dark outline, then teal) ---
    for w, col in ((42, TEAL_DARK + (255,)), (32, TEAL + (255,))):
        round_line(d, [(368, 630), (336, 676), (366, 700), (436, 712)], w, col)
        round_line(d, [(656, 630), (688, 676), (658, 700), (588, 712)], w, col)

    # --- coffee cup, held front and centre ---
    rr(d, (432, 648, 592, 796), 30, fill=CUP + (255,), outline=CUP_DARK + (255,), width=s(6))
    # cream band with a little heart
    rr(d, (432, 700, 592, 742), 18, fill=FACE + (255,))
    heart(d, 512, 721, 16, HEART + (255,))
    # handle
    d.arc([s(580), s(672), s(662), s(764)], start=-90, end=90,
          fill=CUP_DARK + (255,), width=s(18))
    # soft light stripe on the cup
    rr(d, (448, 660, 466, 786), 9, fill=(255, 255, 255, 70))
    # coffee surface
    ell(d, (440, 640, 584, 672), fill=COFFEE + (255,))
    d.arc([s(452), s(644), s(572), s(668)], start=200, end=340,
          fill=(190, 140, 95, 255), width=s(5))

    # --- little mitten hands gripping the cup ---
    ell(d, (414, 690, 462, 738), fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(5))
    ell(d, (562, 690, 610, 738), fill=TEAL + (255,), outline=TEAL_DARK + (255,), width=s(5))

    # --- steam curls rising from the cup ---
    steam_curve(d, 478, 552, 646, 0.0, 14, (255, 255, 255, 190))
    steam_curve(d, 542, 536, 646, 1.6, 14, (255, 255, 255, 190))
    steam_curve(d, 512, 562, 646, 3.1, 10, (255, 255, 255, 150))

    # --- floating hearts and sparkles ---
    heart(d, 238, 300, 22, HEART + (235,))
    heart(d, 792, 268, 17, HEART + (220,))
    heart(d, 812, 560, 13, (255, 178, 150, 220))
    sparkle(d, 210, 560, 18, AMBER + (235,))
    sparkle(d, 830, 430, 15, AMBER + (225,))
    sparkle(d, 700, 170, 13, (255, 255, 255, 230))
    sparkle(d, 300, 150, 12, (255, 255, 255, 210))

    # --- coffee beans resting on the table ---
    coffee_bean(d, 232, 896, 26, 16, -18)
    coffee_bean(d, 300, 916, 24, 15, 24)
    coffee_bean(d, 786, 900, 25, 15, 12)
    coffee_bean(d, 846, 922, 22, 14, -30)

    img = Image.alpha_composite(img.convert("RGBA"), layer)
    img = img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    return img


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    img = build()
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main(sys.argv)
