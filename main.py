#!/usr/bin/env python3
"""Sleepy owl barista pouring a hilariously crooked latte heart.

Programmatic PIL illustration, deterministic, no network.
Writes exactly one 1024x1024 PNG to /output/entry.png
(or ./output/entry.png when /output is not present, for local runs).
"""
import math
import os
import shutil

from PIL import Image, ImageDraw

S = 4                      # supersample factor
W = H = 1024
INK = (74, 44, 32)         # warm dark-brown outline


def C(hexstr):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), C("#f7dfba"))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # -- scaled primitives (coords in 1024 space) --
    def box(self, b):
        return [v * S for v in b]

    def ellipse(self, b, fill=None, outline=None, width=1):
        self.d.ellipse(self.box(b), fill=fill,
                       outline=outline, width=int(width * S))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rrect(self, b, rad, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self.box(b), radius=rad * S, fill=fill,
                                 outline=outline, width=int(width * S))

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=int(width * S),
                        joint="curve")

    def line(self, pts, fill, width=4):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=int(width * S), joint="curve")
        for x, y in (p[0], p[-1]):          # round caps
            r = width * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, b, a0, a1, fill, width=4):
        self.d.arc(self.box(b), a0, a1, fill=fill, width=int(width * S))

    def pieslice(self, b, a0, a1, fill=None, outline=None, width=1):
        self.d.pieslice(self.box(b), a0, a1, fill=fill, outline=outline,
                        width=int(width * S))


def bez(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def gradient(img, top, bottom):
    """Vertical gradient background, cheap via a 1px-wide strip."""
    strip = Image.new("RGB", (1, H * S))
    px = strip.load()
    for y in range(H * S):
        t = y / (H * S - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    img.paste(strip.resize((W * S, H * S)), (0, 0))


def draw_z(cv, x, y, size, color, width=7):
    """A crisp hand-drawn Z from three strokes (no font dependency)."""
    cv.line([(x, y), (x + size, y)], color, width)
    cv.line([(x + size, y), (x, y + size * 1.15)], color, width)
    cv.line([(x, y + size * 1.15), (x + size, y + size * 1.15)], color, width)


def crooked_heart(cv, cx, cy, w, h):
    """Latte heart gone wrong: one huge lobe, one shrivelled lobe,
    the whole thing sheared and its tip bent hard to the right."""
    pts = []
    for i in range(121):
        t = 2 * math.pi * i / 120
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        nx, ny = x / 17.0, -y / 17.0          # ny: -1 top .. +1 tip
        # asymmetry: left side balloons, right side caves in
        if nx < 0:
            nx *= 1.22
        else:
            nx *= 0.68
        # shear grows toward the tip, so the point flops sideways
        nx += 0.38 * max(0.0, ny) ** 1.5
        # left lobe rides high, right lobe sags
        ny += -0.10 if nx < 0 else 0.12
        pts.append((cx + nx * w / 2, cy + ny * h / 2))
    cv.poly(pts, fill=C("#fff6e8"), outline=C("#e8b98a"), width=3)
    # a dribbly milk splodge escaping the shrivelled side
    cv.circle(cx + w * 0.42, cy + h * 0.18, 13, fill=C("#fff6e8"))
    cv.circle(cx + w * 0.52, cy + h * 0.30, 8, fill=C("#fff6e8"))
    cv.circle(cx - w * 0.55, cy - h * 0.05, 9, fill=C("#fff6e8"))


def background(cv):
    gradient(cv.img, C("#f9e3ba"), C("#f3c48d"))
    d = cv.d
    # sun glow, top right
    for r, a in [(420, 26), (320, 34), (230, 44)]:
        cv.circle(880, 90, r, fill=(255, 214, 140, a))
    # arched cafe window, left, with a rising sun
    cv.rrect([52, 92, 330, 560], 130, fill=C("#bfe0e8"), outline=INK, width=7)
    cv.circle(150, 470, 74, fill=C("#ffd166"), outline=C("#e89b3c"), width=5)
    cv.poly([(112, 552), (176, 460), (242, 552)], fill=C("#8fb8a8"))
    cv.poly([(200, 552), (268, 470), (316, 552)], fill=C("#7aa892"))
    cv.line([(191, 100), (191, 560)], INK, 6)
    cv.line([(56, 330), (326, 330)], INK, 6)
    # shelf with jars and cups, right (muted, stays behind the subject)
    for sy in (196, 316):
        cv.rrect([700, sy, 982, sy + 16], 6, fill=C("#a9714b"),
                 outline=INK, width=4)
    jars = [(724, 196, "#d98c6a"), (792, 196, "#8fb8a8"), (862, 196, "#e4b95b"),
            (930, 196, "#c97b84"), (736, 316, "#8fb8a8"), (812, 316, "#e4b95b"),
            (888, 316, "#d98c6a")]
    for x, base, col in jars:
        cv.rrect([x, base - 62, x + 48, base], 10, fill=C(col),
                 outline=INK, width=4)
        cv.rrect([x + 6, base - 76, x + 42, base - 60], 6, fill=C("#7c4a2d"),
                 outline=INK, width=3)
    # hanging lamps, clear of the bunting
    for lx in (452, 628):
        cv.line([(lx, 0), (lx, 118)], INK, 5)
        cv.poly([(lx - 48, 172), (lx + 48, 172), (lx + 22, 114), (lx - 22, 114)],
                fill=C("#3f7d74"), outline=INK, width=5)
        cv.circle(lx, 182, 16, fill=C("#ffe9a8"), outline=C("#e89b3c"), width=4)
    # bunting across the top
    cols = ["#e2725b", "#e4b95b", "#3f7d74", "#c97b84", "#8fb8a8"]
    rope = bez((-10, 26), (330, 96), (700, 96), (1034, 18), 60)
    cv.line(rope, INK, 4)
    for i in range(11):
        x, y = rope[4 + i * 5]
        cv.poly([(x - 26, y), (x + 26, y + 4), (x, y + 54)],
                fill=C(cols[i % len(cols)]), outline=INK, width=3)


def counter(cv):
    # wooden counter the owl stands behind / mug sits on
    cv.rrect([-10, 838, 1034, 1034], 18, fill=C("#9c6642"),
             outline=INK, width=7)
    cv.rrect([-10, 838, 1034, 884], 18, fill=C("#b57e52"),
             outline=INK, width=5)
    for x in range(90, 1024, 150):
        cv.line([(x, 892), (x - 24, 1024)], C("#7c4a2d"), 5)
    # croissant on a plate, resting on the counter top at far left
    cv.ellipse([30, 824, 226, 868], fill=C("#fff6e8"), outline=INK, width=5)
    cv.arc([58, 792, 198, 856], 180, 360, C("#d98c3c"), 30)
    cv.arc([58, 792, 198, 856], 180, 360, INK, 4)
    for x in (94, 128, 162):
        cv.line([(x, 802), (x - 7, 834)], C("#a8641f"), 6)


def owl(cv):
    # ---- body: one round, slightly slumped ball of feathers ----
    cv.ellipse([168, 268, 596, 872], fill=C("#a9714b"), outline=INK, width=8)
    # ruffled ear tufts, sticking out at sleepy angles
    cv.poly([(240, 336), (206, 232), (268, 282), (292, 222), (330, 300)],
            fill=C("#8a5636"), outline=INK, width=6)
    cv.poly([(524, 336), (562, 240), (498, 286), (476, 230), (438, 300)],
            fill=C("#8a5636"), outline=INK, width=6)
    # stray ruffled feathers on the crown
    for pts in [[(356, 286), (344, 232), (386, 268)],
                [(400, 282), (410, 226), (436, 268)]]:
        cv.poly(pts, fill=C("#8a5636"), outline=INK, width=5)
    # belly / facial disc
    cv.ellipse([238, 330, 526, 700], fill=C("#f6e3c2"), outline=INK, width=6)
    # speckled chest feathers
    for (x, y) in [(320, 620), (382, 648), (444, 620), (350, 676), (416, 676)]:
        cv.arc([x - 20, y - 14, x + 20, y + 18], 15, 165, C("#d9b98a"), 5)

    # ---- apron: teal, with straps, pocket and a wonky bow ----
    cv.line([(322, 566), (330, 528)], C("#2f665e"), 16)   # neck straps
    cv.line([(442, 566), (434, 528)], C("#2f665e"), 16)
    cv.poly([(292, 556), (472, 556), (522, 872), (242, 872)],
            fill=C("#3f7d74"), outline=INK, width=7)
    cv.line([(292, 556), (472, 556)], C("#2f665e"), 10)
    cv.line([(268, 668), (496, 668)], C("#2f665e"), 8)    # waist seam
    cv.rrect([330, 716, 434, 806], 14, fill=C("#357065"),
             outline=INK, width=5)                        # pocket
    cv.circle(382, 762, 26, fill=C("#fff6e8"), outline=INK, width=4)
    cv.arc([364, 748, 400, 772], 0, 180, C("#8a5636"), 9)  # cup motif
    # bow tied at the side, one loop drooping
    cv.poly([(494, 640), (562, 596), (558, 668)], fill=C("#e2725b"),
            outline=INK, width=5)
    cv.poly([(494, 648), (550, 700), (506, 716)], fill=C("#e2725b"),
            outline=INK, width=5)
    cv.circle(496, 646, 15, fill=C("#c4553f"), outline=INK, width=4)

    # ---- drooping left wing (the tired one) ----
    cv.ellipse([150, 520, 292, 800], fill=C("#8a5636"), outline=INK, width=7)
    for i in range(3):
        cv.arc([176 + i * 8, 600 + i * 52, 274, 740 + i * 24], 300, 80,
               C("#c9a06f"), 6)

    # ---- face ----
    # heavy brow ridges, angled down toward the middle: pure sleepiness
    cv.line([(252, 392), (352, 424)], INK, 13)
    cv.line([(512, 392), (414, 424)], INK, 13)
    # left eye: half-shut under a drooping lid
    cv.circle(306, 456, 52, fill=(255, 255, 255), outline=INK, width=6)
    cv.circle(318, 470, 24, fill=C("#33241c"))
    cv.circle(326, 462, 8, fill=(255, 255, 255))
    cv.pieslice([252, 402, 360, 510], 180, 360, fill=C("#a9714b"))
    cv.line([(254, 456), (358, 456)], INK, 9)            # lid line
    cv.line([(272, 478), (262, 496)], INK, 6)            # lashes
    cv.line([(306, 486), (302, 504)], INK, 6)
    # right eye: wide open, staring down at the mug in horror
    cv.circle(458, 456, 54, fill=(255, 255, 255), outline=INK, width=6)
    cv.circle(482, 478, 25, fill=C("#33241c"))
    cv.circle(490, 470, 8, fill=(255, 255, 255))
    # eye bags
    cv.arc([262, 478, 350, 528], 20, 160, C("#c9a06f"), 6)
    cv.arc([414, 478, 502, 528], 20, 160, C("#c9a06f"), 6)
    # tiny beak, lower half dropped open in a yawn
    cv.poly([(348, 506), (416, 506), (382, 542)], fill=C("#f2a03d"),
            outline=INK, width=5)
    cv.poly([(362, 544), (402, 544), (382, 572)], fill=C("#d97f26"),
            outline=INK, width=4)
    # blush
    cv.ellipse([238, 512, 300, 546], fill=(242, 150, 130, 150))
    cv.ellipse([464, 512, 526, 546], fill=(242, 150, 130, 150))
    # sleepy Zzz drifting up-left
    draw_z(cv, 120, 300, 34, C("#7a6aa8"), 8)
    draw_z(cv, 84, 224, 46, C("#7a6aa8"), 10)
    draw_z(cv, 40, 128, 60, C("#7a6aa8"), 12)


def pitcher_and_stream(cv):
    # reaching right wing, stretched toward the mug
    cv.poly([(496, 612), (626, 516), (668, 566), (548, 712), (500, 688)],
            fill=C("#8a5636"), outline=INK, width=7)
    for i in range(3):
        cv.line([(556 + i * 34, 606 - i * 20), (584 + i * 34, 648 - i * 20)],
                C("#6f4127"), 6)
    # steel milk pitcher, tipped toward the mug
    cv.poly([(612, 486), (742, 446), (724, 600), (640, 622)],
            fill=C("#cfd8dc"), outline=INK, width=7)
    cv.poly([(612, 486), (742, 446), (736, 492), (620, 528)],
            fill=C("#eceff1"), outline=INK, width=5)
    cv.ellipse([612, 452, 742, 500], fill=C("#fff6e8"), outline=INK, width=5)
    # spout lip pointing down-right, where the milk leaves
    cv.poly([(724, 470), (776, 512), (730, 536)], fill=C("#b0bec5"),
            outline=INK, width=6)
    # handle
    cv.arc([560, 470, 660, 600], 90, 280, INK, 13)
    cv.arc([560, 470, 660, 600], 90, 280, C("#90a4ae"), 7)
    # shine
    cv.line([(652, 530), (664, 596)], (255, 255, 255, 190), 12)
    # the milk stream: one clean white arc into the mug
    stream = bez((768, 520), (806, 584), (800, 646), (762, 702), 40)
    cv.line(stream, C("#c9a06f"), 22)
    cv.line(stream, C("#fffaf0"), 15)
    cv.circle(762, 708, 14, fill=C("#fffaf0"))


def mug(cv):
    # saucer
    cv.ellipse([548, 920, 940, 992], fill=C("#fff6e8"), outline=INK, width=6)
    cv.ellipse([606, 936, 882, 976], fill=C("#ecd9b8"))
    # handle, right side
    cv.arc([852, 742, 1006, 918], -78, 82, INK, 30)
    cv.arc([852, 742, 1006, 918], -78, 82, C("#e2725b"), 18)
    # ceramic body
    cv.poly([(572, 716), (916, 716), (884, 936), (604, 936)],
            fill=C("#e2725b"), outline=INK, width=8)
    cv.poly([(572, 716), (916, 716), (908, 786), (580, 786)],
            fill=C("#ea8a72"))
    # coffee surface, tipped toward the viewer so the art reads big
    cv.ellipse([556, 618, 932, 812], fill=C("#fff6e8"), outline=INK, width=8)
    cv.ellipse([580, 634, 908, 796], fill=C("#6f4127"))
    cv.ellipse([602, 646, 886, 784], fill=C("#7c4a2d"))
    # THE crooked heart, huge and unmistakable
    crooked_heart(cv, 732, 712, 222, 148)
    # steam curls, kept clear of the pitcher and the milk stream
    for pts in [bez((876, 612), (906, 562), (864, 534), (892, 484)),
                bez((826, 600), (850, 556), (818, 530), (840, 488))]:
        cv.line(pts, (255, 255, 255, 190), 11)
    # spoon resting on the saucer
    cv.line([(612, 962), (716, 946)], C("#90a4ae"), 10)
    cv.ellipse([706, 928, 762, 960], fill=C("#cfd8dc"), outline=INK, width=4)


def main():
    cv = Canvas()
    background(cv)
    owl(cv)
    pitcher_and_stream(cv)
    counter(cv)
    mug(cv)
    img = cv.img.resize((W, H), Image.LANCZOS)

    out_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR")
               or ("/output" if os.path.isdir("/output") else "output"))
    os.makedirs(out_dir, exist_ok=True)
    # clean only the contents of the output folder, never the folder itself
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isdir(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
    img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
