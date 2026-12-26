#!/usr/bin/env python3
"""Wordless picture: a tiny hamster hauling an enormous croissant.

Drawn entirely with Pillow vector shapes at 2x and downscaled.
No text, no fonts, no network, fixed seed: fully deterministic.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
INK = (74, 42, 28)         # warm dark-brown outline


def sc(v):
    return v * S


def box(cx, cy, rx, ry):
    return [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, y0, y1, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(int(sc(y0)), int(sc(y1))):
        t = (y - sc(y0)) / max(1.0, sc(y1 - y0))
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, t))


def rot_ellipse(base, cx, cy, rx, ry, angle, fill, outline=None, width=0):
    pad = int(sc(max(rx, ry)) + sc(width) + 8)
    layer = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([pad - sc(rx), pad - sc(ry), pad + sc(rx), pad + sc(ry)],
              fill=fill, outline=outline, width=int(sc(width)) if width else 1)
    layer = layer.rotate(angle, resample=Image.BICUBIC, center=(pad, pad))
    base.alpha_composite(layer, (int(sc(cx)) - pad, int(sc(cy)) - pad))


def soft_shadow(base, cx, cy, rx, ry, alpha=110):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx, cy, rx, ry), fill=(60, 30, 18, alpha))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(14))))


def thick_line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=int(sc(width)), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x, y, r, r), fill=fill)


def arc_line(d, bbox, start, end, fill, width):
    d.arc([sc(v) for v in bbox], start, end, fill=fill, width=int(sc(width)))


def background(img, rng):
    vgrad(img, 0, 700, (253, 238, 205), (247, 214, 160))
    d = ImageDraw.Draw(img, "RGBA")
    # teal tile backsplash
    d.rectangle([0, sc(430), W, sc(700)], fill=(94, 158, 152, 255))
    for i in range(9):
        x = i * 128
        d.line([(sc(x), sc(430)), (sc(x), sc(700))], fill=(70, 128, 124, 160),
               width=int(sc(4)))
    for y in (520, 610):
        d.line([(0, sc(y)), (W, sc(y))], fill=(70, 128, 124, 160),
               width=int(sc(4)))
    d.rectangle([0, sc(424), W, sc(436)], fill=(70, 128, 124, 255))
    # window with morning sky, upper left
    d.rounded_rectangle([sc(56), sc(52), sc(330), sc(356)], radius=sc(18),
                        fill=(178, 222, 235, 255), outline=(150, 96, 58, 255),
                        width=int(sc(14)))
    d.ellipse(box(150, 140, 52, 52), fill=(255, 214, 92, 255))
    for cx, cy, rx in ((238, 150, 58), (282, 132, 42), (120, 268, 66),
                       (176, 250, 46)):
        d.ellipse(box(cx, cy, rx, rx * 0.42), fill=(255, 252, 244, 235))
    d.line([(sc(193), sc(52)), (sc(193), sc(356))], fill=(150, 96, 58, 255),
           width=int(sc(10)))
    d.line([(sc(56), sc(204)), (sc(330), sc(204))], fill=(150, 96, 58, 255),
           width=int(sc(10)))
    # checked curtain corners
    for x0 in (56, 262):
        d.polygon([(sc(x0), sc(52)), (sc(x0 + 68), sc(52)),
                   (sc(x0 + 40), sc(190)), (sc(x0), sc(210))],
                  fill=(216, 84, 74, 255))
        for k in range(3):
            yy = 84 + k * 40
            d.line([(sc(x0 + 4), sc(yy)), (sc(x0 + 58 - k * 8), sc(yy))],
                   fill=(255, 226, 205, 200), width=int(sc(7)))
    # shelf with plain jars and a plant, upper right
    d.rectangle([sc(560), sc(196), sc(976), sc(218)], fill=(150, 96, 58, 255))
    d.polygon([(sc(596), sc(218)), (sc(632), sc(218)), (sc(596), sc(262))],
              fill=(120, 74, 44, 255))
    d.polygon([(sc(940), sc(218)), (sc(904), sc(218)), (sc(940), sc(262))],
              fill=(120, 74, 44, 255))
    jar_cols = [(233, 150, 66), (196, 74, 62), (240, 205, 120)]
    for i, col in enumerate(jar_cols):
        x = 600 + i * 108
        d.rounded_rectangle([sc(x), sc(104), sc(x + 76), sc(196)],
                            radius=sc(14), fill=col + (255,),
                            outline=INK + (255,), width=int(sc(5)))
        d.rectangle([sc(x - 4), sc(88), sc(x + 80), sc(108)],
                    fill=(120, 74, 44, 255))
        d.ellipse(box(x + 24, 138, 10, 26), fill=(255, 255, 255, 110))
    # potted herb
    d.polygon([(sc(896), sc(196)), (sc(962), sc(196)), (sc(950), sc(140)),
               (sc(908), sc(140))], fill=(198, 96, 62, 255),
              outline=INK + (255,), width=int(sc(5)))
    for ang in (-52, -26, 0, 26, 52):
        ex = 929 + 62 * math.sin(math.radians(ang))
        ey = 140 - 62 * math.cos(math.radians(ang))
        thick_line(d, [(929, 146), (ex, ey)], (74, 140, 78, 255), 9)
        rot_ellipse(img, ex, ey, 22, 11, -ang, (96, 168, 92, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # hanging pan silhouette
    d.line([(sc(470), sc(60)), (sc(470), sc(120))], fill=INK + (255,),
           width=int(sc(8)))
    d.ellipse(box(470, 196, 66, 66), fill=(84, 92, 104, 255),
              outline=INK + (255,), width=int(sc(6)))
    d.ellipse(box(470, 196, 46, 46), fill=(120, 130, 144, 255))
    d.ellipse(box(448, 172, 16, 10), fill=(255, 255, 255, 120))
    # wooden counter
    vgrad(img, 700, 1024, (196, 132, 80), (150, 92, 52))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, sc(692), W, sc(714)], fill=(120, 74, 44, 255))
    d.rectangle([0, sc(692), W, sc(700)], fill=(226, 168, 112, 255))
    for y in (792, 884, 968):
        d.line([(0, sc(y)), (W, sc(y))], fill=(128, 80, 46, 170),
               width=int(sc(5)))
    for _ in range(46):
        x, y = rng.uniform(0, 1024), rng.uniform(724, 1010)
        ln = rng.uniform(30, 130)
        d.line([(sc(x), sc(y)), (sc(x + ln), sc(y + rng.uniform(-3, 3)))],
               fill=(140, 90, 52, 110), width=int(sc(3)))
    # warm light wash from the window
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    wd.polygon([(sc(70), sc(360)), (sc(330), sc(360)), (sc(760), sc(1024)),
                (sc(120), sc(1024))], fill=(255, 220, 140, 52))
    img.alpha_composite(wash.filter(ImageFilter.GaussianBlur(sc(30))))


def croissant(img, rng):
    soft_shadow(img, 650, 822, 340, 28, 72)
    d = ImageDraw.Draw(img, "RGBA")
    # flour drag-smear trailing to the right, under the pastry
    for i in range(26):
        x = rng.uniform(560, 1000)
        y = 792 + rng.uniform(-14, 30) + (x - 560) * 0.02
        rx = rng.uniform(26, 84)
        d.ellipse(box(x, y, rx, rx * 0.16), fill=(255, 250, 236, 66))
    for k in range(4):
        y = 776 + k * 18
        thick_line(d, [(600, y), (990, y + 12)], (255, 250, 236, 66), 6)
    # overturned plate the croissant escaped from, far right
    rot_ellipse(img, 946, 748, 64, 20, 20, (244, 240, 230, 255),
                INK + (255,), 6)
    rot_ellipse(img, 946, 743, 40, 12, 20, (214, 224, 228, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # crescent of plump bands: pointed tips curving down, huge middle
    segs = []
    for i in range(11):
        t = -1.0 + i * 0.2
        cx = 648 + t * 310
        cy = 684 - (1 - t * t) * 158
        r = 184 - abs(t) ** 1.5 * 118
        segs.append((t, cx, cy, r))
    # draw tips first so the fat middle overlaps them
    for t, cx, cy, r in sorted(segs, key=lambda s: -abs(s[0])):
        ang = -t * 52
        base = lerp((240, 170, 78), (204, 112, 42), abs(t) * 0.8)
        rot_ellipse(img, cx, cy, r * 0.56, r, ang,
                    base + (255,), INK + (255,), 7)
        # baked shading low on the band
        rot_ellipse(img, cx + r * 0.08, cy + r * 0.54, r * 0.38, r * 0.40,
                    ang, lerp(base, (150, 78, 30), 0.55) + (140,))
        # glossy egg-wash highlight high on the band
        rot_ellipse(img, cx - r * 0.16, cy - r * 0.48, r * 0.30, r * 0.20,
                    ang - 14, (255, 224, 150, 205))
        rot_ellipse(img, cx - r * 0.20, cy - r * 0.60, r * 0.14, r * 0.09,
                    ang - 14, (255, 246, 205, 230))
    d = ImageDraw.Draw(img, "RGBA")
    # two gentle flaky curves running down each fat band
    for t, cx, cy, r in segs:
        if abs(t) > 0.85:
            continue
        for off in (-0.20, 0.14):
            pts = []
            for k in range(17):
                f = k / 16
                pts.append((cx + off * r + math.sin(f * math.pi) * r * 0.20
                            - t * (f - 0.5) * r * 0.55,
                            cy - r * 0.78 + f * r * 1.56))
            thick_line(d, pts, (166, 92, 36, 130), 5)
    # toasted speckles and crumbs
    for _ in range(60):
        t = rng.uniform(-1, 1)
        cx = 648 + t * 310 + rng.uniform(-34, 34)
        cy = 684 - (1 - t * t) * 158 + rng.uniform(-80, 90)
        r = rng.uniform(2.5, 6)
        d.ellipse(box(cx, cy, r, r * 0.7), fill=(146, 80, 32, 150))
    for _ in range(64):
        x = rng.uniform(300, 1010)
        y = rng.uniform(768, 872)
        r = rng.uniform(3, 10)
        d.ellipse(box(x, y, r, r * 0.72),
                  fill=rng.choice([(222, 150, 70, 255), (196, 116, 48, 255),
                                   (244, 196, 116, 255)]),
                  outline=(150, 88, 38, 255), width=int(sc(2)))
    # warm aroma swirls rising off the pastry
    for x0, ph in ((520, 0.0), (648, 1.4), (776, 2.6)):
        pts = []
        for k in range(41):
            f = k / 40
            pts.append((x0 + 30 * math.sin(ph + f * 5.2), 338 - f * 118))
        thick_line(d, pts, (255, 252, 240, 165), 9)


def rope_and_hamster(img, rng):
    d = ImageDraw.Draw(img, "RGBA")
    soft_shadow(img, 196, 824, 132, 26, 120)
    d = ImageDraw.Draw(img, "RGBA")
    # rope wrapped twice around the croissant, front strands only
    for off in (0, 30):
        pts = [(548 + off, 362), (516 + off, 508), (524 + off, 640),
               (548 + off, 700)]
        thick_line(d, pts, (166, 52, 48, 255), 15)
        thick_line(d, pts, (214, 96, 84, 255), 6)
    # taut rope from the wrap down-left to the hamster's paws
    p0, p1 = (522, 566), (262, 660)
    thick_line(d, [p0, p1], (166, 52, 48, 255), 16)
    thick_line(d, [p0, p1], (214, 96, 84, 255), 7)
    for k in range(9):  # rope twist ticks
        f = 0.06 + k * 0.11
        x = p0[0] + (p1[0] - p0[0]) * f
        y = p0[1] + (p1[1] - p0[1]) * f
        thick_line(d, [(x - 7, y - 9), (x + 7, y + 9)], (140, 40, 38, 255), 5)
    # strain ticks radiating behind the hamster
    for (x1, y1, x2, y2) in ((66, 560, 30, 532), (52, 640, 12, 640),
                             (74, 724, 38, 756), (120, 516, 100, 476)):
        thick_line(d, [(x1, y1), (x2, y2)], INK + (200,), 8)
    # braced hind legs and big pink feet, dug in
    rot_ellipse(img, 236, 772, 52, 26, -32, (214, 138, 78, 255),
                INK + (255,), 6)
    rot_ellipse(img, 150, 788, 46, 24, 18, (214, 138, 78, 255),
                INK + (255,), 6)
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, ang in ((268, 806, -14), (118, 814, 10)):
        rot_ellipse(img, cx, cy, 44, 17, ang, (244, 168, 158, 255),
                    INK + (255,), 5)
        for toe in (-26, -8, 10, 27):
            d.ellipse(box(cx + toe, cy - 13, 9, 9), fill=(244, 168, 158, 255),
                      outline=INK + (255,), width=int(sc(4)))
    # plump body leaning hard away from the load (toward viewer-left)
    rot_ellipse(img, 192, 688, 96, 112, 34, (232, 162, 92, 255),
                INK + (255,), 7)
    rot_ellipse(img, 158, 716, 58, 78, 34, (253, 238, 214, 255))   # belly
    rot_ellipse(img, 238, 622, 52, 70, 34, (198, 122, 62, 170))    # back shade
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(104, 760, 20, 20), fill=(253, 238, 214, 255),
              outline=INK + (255,), width=int(sc(5)))               # tail stub
    # fur strokes on the back
    for _ in range(38):
        x = rng.uniform(196, 272)
        y = rng.uniform(596, 742)
        thick_line(d, [(x, y), (x + rng.uniform(8, 20), y + rng.uniform(6, 16))],
                   (186, 112, 56, 150), 4)
    # ears, flattened back with effort
    rot_ellipse(img, 196, 540, 34, 30, -28, (232, 162, 92, 255),
                INK + (255,), 6)
    rot_ellipse(img, 198, 544, 18, 15, -28, (244, 168, 158, 255))
    rot_ellipse(img, 268, 556, 28, 25, 24, (214, 138, 78, 255),
                INK + (255,), 6)
    rot_ellipse(img, 268, 558, 14, 12, 24, (240, 152, 142, 255))
    # head with bulging cheek pouches
    rot_ellipse(img, 216, 606, 82, 74, 18, (240, 178, 108, 255),
                INK + (255,), 7)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(162, 648, 46, 40), fill=(253, 238, 214, 255))     # cheek
    d.ellipse(box(262, 640, 34, 32), fill=(250, 226, 196, 255))     # cheek
    d.ellipse(box(150, 634, 22, 16), fill=(242, 128, 108, 190))     # blush
    d.ellipse(box(272, 626, 17, 13), fill=(242, 128, 108, 170))
    # squeezed-shut eye, straining brow, grimacing mouth with teeth
    arc_line(d, [168, 584, 216, 622], 15, 165, INK + (255,), 9)
    thick_line(d, [(170, 572), (214, 588)], INK + (255,), 10)
    d.ellipse(box(206, 640, 13, 9), fill=(214, 92, 92, 255),
              outline=INK + (255,), width=int(sc(4)))               # nose
    d.rounded_rectangle([sc(178), sc(664), sc(236), sc(696)], radius=sc(10),
                        fill=(255, 252, 246, 255), outline=INK + (255,),
                        width=int(sc(5)))
    for x in (193, 207, 221):
        d.line([(sc(x), sc(666)), (sc(x), sc(694))], fill=INK + (255,),
               width=int(sc(4)))
    d.line([(sc(180), sc(680)), (sc(234), sc(680))], fill=INK + (255,),
           width=int(sc(4)))
    # whiskers swept back
    for dy in (-12, 0, 12):
        thick_line(d, [(168, 646 + dy), (96, 634 + dy * 2)],
                   (120, 84, 58, 220), 4)
    # both arms hauling the rope over one shoulder
    thick_line(d, [(238, 664), (272, 648)], (232, 162, 92, 255), 34)
    thick_line(d, [(232, 700), (266, 676)], (214, 138, 78, 255), 30)
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy in ((274, 646), (268, 678)):
        d.ellipse(box(cx, cy, 21, 19), fill=(244, 190, 170, 255),
                  outline=INK + (255,), width=int(sc(5)))
        for toe in (-11, 0, 11):
            arc_line(d, [cx + toe - 7, cy - 12, cx + toe + 7, cy + 8],
                     200, 340, INK + (255,), 4)
    # sweat drops flying off
    for cx, cy, r, ang in ((128, 520, 17, -30), (88, 584, 13, -48),
                           (300, 512, 14, 26), (330, 584, 11, 44)):
        rot_ellipse(img, cx, cy, r * 0.72, r * 1.25, ang,
                    (116, 196, 232, 255), (52, 120, 168, 255), 4)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse(box(cx - r * 0.3, cy - r * 0.4, r * 0.24, r * 0.36),
                  fill=(255, 255, 255, 220))
    # scuff marks where the feet dig in
    d = ImageDraw.Draw(img, "RGBA")
    for cx in (268, 118):
        for k in range(3):
            arc_line(d, [cx - 52 - k * 16, 800, cx + 30, 856 - k * 6],
                     8, 80, (110, 66, 38, 170), 5)


def main():
    rng = random.Random(20261227)
    img = Image.new("RGBA", (W, H), (253, 238, 205, 255))
    background(img, rng)
    croissant(img, rng)
    rope_and_hamster(img, rng)
    out_img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    if len(sys.argv) > 1:
        dest = sys.argv[1]
    elif os.path.isdir("/output") and os.access("/output", os.W_OK):
        dest = "/output/entry.png"
    else:
        dest = os.path.join(os.getcwd(), "entry.png")
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    out_img.save(dest, "PNG", optimize=True)
    print(dest)


if __name__ == "__main__":
    main()
