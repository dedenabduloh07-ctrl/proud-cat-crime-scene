"""Proud cat, obvious crime scene, wordless (revised after viewing a first render). Finisher pass: PNG verified 1024x1024.

Deterministic standard-library illustration, 1024x1024 PNG: an
orange cat sitting tall and serene beside an overturned flowerpot,
soil and plant spilled across the floor, one paw resting on the
evidence. No text anywhere; the smug face carries the joke.
"""
import os
import struct
import zlib
from math import cos, sin, pi
from pathlib import Path

S = 1024
DARK = (46, 36, 40)


class Art:
    def __init__(self, bg):
        self.buf = bytearray(bytes(bg) * S * S)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(S, int(x1))
        if x1 <= x0:
            return
        row = bytes(c) * (x1 - x0)
        for y in range(max(0, int(y0)), min(S, int(y1))):
            i = (y * S + x0) * 3
            self.buf[i:i + len(row)] = row

    def oval(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            k = (y - cy) / ry
            if abs(k) <= 1:
                d = rx * (1 - k * k) ** 0.5
                self.rect(cx - d, y, cx + d, y + 1, c)

    def disc(self, cx, cy, r, c):
        self.oval(cx, cy, r, r, c)

    def shape(self, pts, c):
        top = int(min(y for _, y in pts))
        bot = int(max(y for _, y in pts))
        for y in range(top, bot + 1):
            hits = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if (ay <= y < by) or (by <= y < ay):
                    hits.append(ax + (y - ay) * (bx - ax) / (by - ay))
            hits.sort()
            for a, b in zip(hits[::2], hits[1::2]):
                self.rect(a, y, b, y + 1, c)

    def stroke(self, x0, y0, x1, y1, w, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            self.disc(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, w / 2, c)

    def curve(self, cx, cy, r, a0, a1, w, c):
        last = None
        for i in range(61):
            a = a0 + (a1 - a0) * i / 60
            p = (cx + r * cos(a), cy + r * sin(a))
            if last:
                self.stroke(last[0], last[1], p[0], p[1], w, c)
            last = p

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.buf[y * S * 3:(y + 1) * S * 3])
                       for y in range(S))

        def part(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + part(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
               + part(b"IDAT", zlib.compress(raw, 6)) + part(b"IEND", b""))
        Path(path).write_bytes(png)


def leaf(a, x, y, ang, size, c):
    tip = (x + size * cos(ang), y + size * sin(ang))
    side = ang + pi / 2
    a.shape([(x, y),
             (x + size * 0.45 * cos(ang) + size * 0.22 * cos(side),
              y + size * 0.45 * sin(ang) + size * 0.22 * sin(side)),
             tip,
             (x + size * 0.45 * cos(ang) - size * 0.22 * cos(side),
              y + size * 0.45 * sin(ang) - size * 0.22 * sin(side))], c)


def scene():
    a = Art((214, 232, 224))
    a.rect(0, 760, S, S, (222, 190, 150))            # floor
    a.rect(0, 746, S, 764, (190, 156, 116))
    for x in range(0, S, 170):                        # floorboards
        a.rect(x, 764, x + 5, S, (206, 172, 130))
    a.oval(512, 905, 430, 86, (240, 214, 180))        # rug
    a.oval(512, 905, 398, 72, (232, 196, 158))
    # window with plant-free sill, picture frame askew
    a.rect(96, 110, 360, 430, (250, 248, 240))
    a.rect(116, 130, 340, 410, (170, 214, 232))
    a.disc(282, 196, 38, (252, 214, 110))
    a.oval(180, 330, 90, 34, (255, 255, 255))
    a.rect(218, 130, 234, 410, (250, 248, 240))
    a.rect(116, 262, 340, 278, (250, 248, 240))
    a.shape([(700, 150), (920, 118), (944, 330), (724, 364)], (150, 104, 70))
    a.shape([(722, 172), (900, 144), (920, 312), (742, 342)], (246, 236, 214))
    a.disc(822, 240, 52, (232, 160, 90))              # portrait of a cat
    a.shape([(786, 206), (800, 162), (824, 196)], (232, 160, 90))
    a.shape([(830, 196), (856, 164), (862, 210)], (232, 160, 90))
    # ---- the crime scene: overturned pot, soil, plant ----
    a.oval(700, 872, 250, 52, (96, 66, 44))           # spilled soil
    a.oval(640, 856, 170, 40, (116, 82, 54))
    for (x, y, r) in [(560, 884, 16), (760, 900, 20), (860, 864, 13),
                      (660, 916, 14), (500, 852, 11), (820, 922, 12)]:
        a.disc(x, y, r, (84, 56, 38))
    # pot on its side, rim toward viewer-right
    a.shape([(618, 742), (806, 700), (846, 842), (652, 884)], DARK)
    a.shape([(626, 750), (798, 710), (836, 834), (660, 874)], (206, 104, 66))
    a.oval(824, 772, 44, 76, DARK)
    a.oval(824, 772, 36, 68, (226, 128, 84))
    a.oval(824, 772, 24, 52, (96, 66, 44))            # soil still inside
    a.shape([(660, 796), (812, 762), (824, 792), (672, 828)], (186, 88, 54))
    # plant sprawled out of the pot
    a.stroke(830, 800, 920, 860, 13, (74, 140, 76))
    a.stroke(826, 786, 896, 742, 11, (74, 140, 76))
    leaf(a, 920, 860, -0.5, 96, (92, 168, 92))
    leaf(a, 928, 868, 0.25, 88, (74, 150, 80))
    leaf(a, 896, 742, -1.0, 84, (92, 168, 92))
    leaf(a, 880, 760, -0.2, 76, (110, 186, 104))
    leaf(a, 850, 830, 0.7, 72, (110, 186, 104))
    # soil paw prints leading away, then back
    for (x, y) in [(560, 952), (640, 972), (724, 950), (800, 972)]:
        a.oval(x, y, 17, 12, (116, 82, 54))
        for dx in (-16, 0, 16):
            a.disc(x + dx, y - 16, 6, (116, 82, 54))
    # ---- the proud cat, sitting tall left of the evidence ----
    fur, cream, stripe = (240, 150, 70), (252, 230, 200), (214, 112, 44)
    # tail curled around, tip up like a flag
    a.curve(330, 820, 150, 0.1 * pi, 1.05 * pi, 46, fur)
    a.curve(330, 820, 150, 0.1 * pi, 0.42 * pi, 46, stripe)
    a.disc(196, 724, 30, cream)
    # haunches and upright body
    a.oval(360, 800, 158, 118, DARK)
    a.oval(360, 800, 150, 110, fur)
    a.oval(372, 620, 128, 196, DARK)
    a.oval(372, 620, 120, 188, fur)
    a.oval(386, 664, 74, 140, cream)                  # chest
    for i in range(3):                                # flank stripes
        a.stroke(268, 560 + i * 58, 306, 576 + i * 58, 14, stripe)
        a.stroke(476, 560 + i * 58, 438, 576 + i * 58, 14, stripe)
    # front legs straight, paws together, one paw on the pot rim side
    a.rect(330, 700, 372, 902, fur)
    a.rect(392, 700, 434, 902, fur)
    a.oval(351, 908, 34, 20, cream)
    a.oval(413, 908, 34, 20, cream)
    a.stroke(452, 640, 612, 760, 44, fur)             # accusing paw reach
    a.disc(622, 766, 34, cream)
    # head held high
    a.shape([(282, 392), (300, 268), (372, 352)], DARK)
    a.shape([(288, 386), (304, 288), (360, 350)], fur)
    a.shape([(462, 392), (444, 268), (372, 352)], DARK)
    a.shape([(456, 386), (440, 288), (384, 350)], fur)
    a.shape([(304, 372), (312, 306), (346, 352)], (248, 178, 178))
    a.shape([(440, 372), (432, 306), (398, 352)], (248, 178, 178))
    a.disc(372, 428, 118, DARK)
    a.disc(372, 428, 110, fur)
    a.oval(372, 486, 66, 48, cream)                   # muzzle
    for dx in (-38, 0, 38):                           # forehead stripes
        a.stroke(372 + dx, 330, 372 + dx, 366, 13, stripe)
    # serene closed eyes, tiny smug smile
    a.curve(322, 428, 26, 0.12 * pi, 0.88 * pi, 8, DARK)
    a.curve(422, 428, 26, 0.12 * pi, 0.88 * pi, 8, DARK)
    a.shape([(360, 472), (384, 472), (372, 486)], (214, 96, 110))
    a.curve(372, 486, 26, 0.05 * pi, 0.95 * pi, 7, DARK)
    for sgn in (-1, 1):                               # whiskers
        for dy in (-12, 4, 20):
            a.stroke(372 + sgn * 52, 478 + dy // 2,
                     372 + sgn * 168, 462 + dy, 5, (120, 110, 110))
    return a


def main():
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    scene().save(out / "entry.png")


if __name__ == "__main__":
    main()  # deterministic entrypoint
