#!/usr/bin/env python3
"""Build-time renderer for 'Perfectly Innocent, With Leaves'.

Draws one flat-illustration frame with Pillow: an orange cat sitting
primly with its eyes serenely closed in the middle of a smashed
terracotta plant pot, the plant itself perched on its head like a wig.
The single incriminating clue is the broken pot plus the leafy wig;
everything else stays calm, bold and readable at thumbnail size.

Pillow is only needed here, at build time. The committed entry.png is
what main.py ships, so the grader sandbox needs no third-party code.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2  # supersampling factor; final image is 1024x1024
W = H = 1024 * S

INK = (74, 44, 32)          # warm dark-brown outline
WALL = (222, 234, 214)      # pale sage
WALL_SHADE = (203, 220, 196)
FLOOR = (176, 122, 79)      # warm wood
FLOOR_LINE = (150, 100, 62)
RUG = (238, 220, 188)
CAT = (242, 146, 58)        # orange
CAT_DARK = (214, 110, 38)
CREAM = (255, 240, 219)
PINK = (244, 164, 164)
TERRA = (196, 96, 58)
TERRA_DARK = (164, 72, 42)
SOIL = (92, 62, 42)
SOIL_DARK = (70, 46, 30)
LEAF = (74, 150, 76)
LEAF_DARK = (52, 118, 58)
LEAF_LIGHT = (110, 184, 102)


def sc(points):
    return [(x * S, y * S) for x, y in points]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def leaf(draw, cx, cy, length, width, angle_deg, fill):
    """One pointed leaf: two quadratic-ish arcs approximated by polygons."""
    a = math.radians(angle_deg)
    tip = (cx + length * math.cos(a), cy + length * math.sin(a))
    base = (cx, cy)
    # control offsets perpendicular to the leaf axis
    px, py = -math.sin(a), math.cos(a)
    pts = []
    for t in [i / 12 for i in range(13)]:
        w = width * math.sin(math.pi * t) ** 0.8
        pts.append((base[0] + (tip[0] - base[0]) * t + px * w,
                    base[1] + (tip[1] - base[1]) * t + py * w))
    for t in [i / 12 for i in range(12, -1, -1)]:
        w = width * math.sin(math.pi * t) ** 0.8
        pts.append((base[0] + (tip[0] - base[0]) * t - px * w,
                    base[1] + (tip[1] - base[1]) * t - py * w))
    draw.polygon(sc(pts), fill=fill, outline=INK, width=7 * S)
    mid = [(base[0] + (tip[0] - base[0]) * t,
            base[1] + (tip[1] - base[1]) * t) for t in (0.08, 0.92)]
    draw.line(sc(mid), fill=LEAF_DARK, width=5 * S)


def shard(draw, cx, cy, size, angle_deg, fill=TERRA):
    a = math.radians(angle_deg)
    local = [(-size, size * 0.45), (size * 0.2, -size * 0.7),
             (size, size * 0.35), (size * 0.1, size * 0.62)]
    pts = [(cx + x * math.cos(a) - y * math.sin(a),
            cy + x * math.sin(a) + y * math.cos(a)) for x, y in local]
    draw.polygon(sc(pts), fill=fill, outline=INK, width=7 * S)


def pot_half(draw, cx, cy, flip):
    """One half of the pot, split clean in two beside the cat.

    A wide rim band on top and a tapering body below read as a
    terracotta flowerpot at thumbnail size; the jagged inner edge
    (toward the cat) is where it broke.
    """
    f = flip  # -1 = left half, +1 = right half; inner edge faces centre
    outer = cx - f * 98
    inner = cx + f * 92
    rim = [(outer - 8, cy - 88), (inner + f * 6, cy - 88),
           (inner - f * 2, cy - 36), (outer + 2, cy - 36)]
    draw.polygon(sc(rim), fill=TERRA_DARK, outline=INK, width=9 * S)
    body = [(outer + 6, cy - 36), (inner - f * 2, cy - 36),
            (inner - f * 34, cy + 18), (inner - f * 6, cy + 58),
            (inner - f * 40, cy + 104), (outer + 34, cy + 104)]
    draw.polygon(sc(body), fill=TERRA, outline=INK, width=9 * S)
    crack = [(cx - f * 30, cy - 20), (cx - f * 14, cy + 26),
             (cx - f * 36, cy + 66), (cx - f * 20, cy + 100)]
    draw.line(sc(crack), fill=INK, width=6 * S, joint="curve")


def main():
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img)

    # --- room: wall, skirting, floor planks, rug ---------------------
    d.rectangle(box(0, 690, 1024, 1024), fill=FLOOR)
    d.rectangle(box(0, 672, 1024, 694), fill=WALL_SHADE)
    for y in (770, 856, 942):
        d.line(sc([(0, y), (1024, y)]), fill=FLOOR_LINE, width=5 * S)
    for x, y in ((180, 728), (560, 812), (300, 900), (820, 900)):
        d.line(sc([(x, y), (x, y + 78)]), fill=FLOOR_LINE, width=5 * S)
    d.ellipse(box(112, 742, 912, 992), fill=RUG, outline=INK, width=8 * S)
    d.ellipse(box(176, 776, 848, 958), outline=(214, 188, 150), width=10 * S)

    # --- soil mound the cat is sitting in ----------------------------
    d.ellipse(box(252, 786, 772, 950), fill=SOIL, outline=INK, width=9 * S)
    for cx, cy, r in ((330, 880, 20), (430, 918, 15), (620, 905, 18),
                      (700, 862, 13), (512, 932, 12), (268, 838, 12)):
        d.ellipse(box(cx - r, cy - r * 0.6, cx + r, cy + r * 0.6),
                  fill=SOIL_DARK)

    # --- smashed pot halves, left and right --------------------------
    pot_half(d, 196, 830, -1)
    pot_half(d, 828, 830, 1)
    shard(d, 168, 936, 52, 18)
    shard(d, 862, 940, 58, -24)
    shard(d, 300, 962, 34, 52, TERRA_DARK)
    shard(d, 726, 966, 36, -48, TERRA_DARK)
    # spilled soil dots trailing from the pot
    for cx, cy, r in ((196, 884, 11), (828, 884, 11), (238, 928, 9),
                      (788, 928, 9), (150, 850, 8), (876, 850, 8)):
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=SOIL)

    # --- tail curled around the right side ---------------------------
    d.arc(box(596, 700, 880, 934), start=-58, end=128,
          fill=CAT, width=64 * S)
    d.arc(box(596, 700, 880, 934), start=-58, end=128,
          fill=INK, width=6 * S)
    for ang in (-30, 8, 46, 84):
        a = math.radians(ang)
        cx, cy = 738 + 142 * math.cos(a), 817 + 117 * math.sin(a)
        d.line(sc([(cx - 15 * math.cos(a), cy - 15 * math.sin(a)),
                   (cx + 15 * math.cos(a), cy + 15 * math.sin(a))]),
               fill=CAT_DARK, width=15 * S)

    # --- body: prim pear shape, cream belly --------------------------
    d.ellipse(box(322, 520, 702, 932), fill=CAT, outline=INK, width=10 * S)
    d.ellipse(box(420, 622, 604, 918), fill=CREAM)
    # haunches
    d.ellipse(box(300, 742, 452, 928), fill=CAT, outline=INK, width=9 * S)
    d.ellipse(box(572, 742, 724, 928), fill=CAT, outline=INK, width=9 * S)
    # hind paws peeking out at the base
    for cx in (352, 672):
        d.ellipse(box(cx - 58, 876, cx + 58, 938), fill=CREAM,
                   outline=INK, width=8 * S)
        for dx in (-20, 20):
            d.line(sc([(cx + dx, 892), (cx + dx, 924)]),
                   fill=INK, width=6 * S)
    # straight front legs, paws neatly together
    for x0 in (446, 518):
        d.rounded_rectangle(box(x0, 700, x0 + 60, 920), radius=28 * S,
                            fill=CAT, outline=INK, width=9 * S)
        d.ellipse(box(x0 - 4, 872, x0 + 64, 934), fill=CREAM,
                   outline=INK, width=8 * S)
        d.line(sc([(x0 + 30, 890), (x0 + 30, 922)]), fill=INK, width=6 * S)
    # a little soil smudged on the left front paw: it was *right there*
    d.ellipse(box(450, 892, 498, 926), fill=SOIL)
    d.ellipse(box(462, 884, 492, 904), fill=SOIL)

    # --- ears ---------------------------------------------------------
    for flip in (-1, 1):
        cx = 512 + flip * 140
        ear = [(cx - flip * 104, 338), (cx + flip * 18, 142),
               (cx + flip * 116, 322)]
        d.polygon(sc(ear), fill=CAT, outline=INK, width=10 * S)
        inner = [(cx - flip * 56, 320), (cx + flip * 16, 196),
                 (cx + flip * 70, 308)]
        d.polygon(sc(inner), fill=PINK)

    # --- head: big, round, far too calm ------------------------------
    d.ellipse(box(318, 238, 706, 612), fill=CAT, outline=INK, width=10 * S)
    # forehead stripes
    for dx, tilt in ((-64, -14), (0, 0), (64, 14)):
        d.line(sc([(512 + dx, 262), (512 + dx + tilt, 322)]),
               fill=CAT_DARK, width=17 * S)
    # cheek stripes
    for flip in (-1, 1):
        for dy in (452, 492):
            d.line(sc([(512 + flip * 188, dy), (512 + flip * 128, dy + 12)]),
                   fill=CAT_DARK, width=14 * S)
    # cream muzzle
    d.ellipse(box(420, 452, 604, 588), fill=CREAM)
    # serenely closed eyes: two downward arcs, saint-like
    d.arc(box(382, 382, 482, 452), start=18, end=162, fill=INK, width=13 * S)
    d.arc(box(542, 382, 642, 452), start=18, end=162, fill=INK, width=13 * S)
    # tiny nose and a perfectly flat, unbothered mouth
    d.polygon(sc([(494, 486), (530, 486), (512, 508)]), fill=PINK,
              outline=INK, width=6 * S)
    d.line(sc([(512, 508), (512, 526)]), fill=INK, width=7 * S)
    d.line(sc([(484, 534), (540, 534)]), fill=INK, width=8 * S)
    # whiskers, relaxed and level
    for flip in (-1, 1):
        for dy, tilt in ((486, -8), (514, 2), (542, 12)):
            d.line(sc([(512 + flip * 66, dy),
                       (512 + flip * 226, dy + tilt)]),
                   fill=INK, width=6 * S)
    # blush: the picture of innocence
    for cx in (386, 638):
        d.ellipse(box(cx - 34, 486, cx + 34, 526), fill=PINK)

    # --- the plant, worn as a wig ------------------------------------
    # stems rising from behind the head
    for dx, top in ((-96, 128), (-34, 96), (34, 96), (96, 128)):
        d.line(sc([(512 + dx * 0.4, 262), (512 + dx, top + 60)]),
               fill=LEAF_DARK, width=11 * S)
    leaf(d, 512, 196, 182, 58, -90, LEAF)          # tall centre leaf
    leaf(d, 456, 208, 172, 54, -126, LEAF_LIGHT)
    leaf(d, 568, 208, 172, 54, -54, LEAF_LIGHT)
    leaf(d, 420, 240, 150, 48, -158, LEAF)
    leaf(d, 604, 240, 150, 48, -22, LEAF)
    leaf(d, 480, 184, 138, 43, -108, LEAF_DARK)
    leaf(d, 544, 184, 138, 43, -72, LEAF_DARK)
    # one leaf drooping over the forehead, unnoticed by its wearer
    leaf(d, 560, 252, 132, 40, 58, LEAF_LIGHT)
    # one small leaf stuck to the cheek
    leaf(d, 640, 548, 74, 26, 34, LEAF)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.resize((1024, 1024), Image.LANCZOS).save(out, "PNG", optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
