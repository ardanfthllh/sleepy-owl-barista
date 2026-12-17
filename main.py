#!/usr/bin/env python3
"""Sleepy owl barista pouring one hilariously crooked latte heart.

Pure-stdlib procedural illustration (zlib/struct PNG writer, scanline
rasteriser, 2x supersampling). Deterministic: no randomness, no clock.
Writes $OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import math
import os
import struct
import zlib

SS = 2            # supersampling factor
W = H = 1024      # final size


def C(hexstr):
    return tuple(int(hexstr[i:i + 2], 16) for i in (0, 2, 4))


# palette -- warm morning cafe
CREAM = C("FFF3DC"); PEACH = C("FFE0B0"); WALL = C("F7D9A8")
WOOD = C("9A5B33"); WOOD_D = C("7A4423"); WOOD_L = C("C07F47")
BROWN = C("8A5A36"); BROWN_D = C("6B4226"); BROWN_L = C("A9744A")
BELLY = C("F6E3C2"); FACE = C("FBEED3")
TEAL = C("2E7D74"); TEAL_D = C("22635C"); TEAL_L = C("43A294")
ORANGE = C("F2994A"); PINK = C("F6A8A0"); RED = C("C94F42")
STEEL = C("C9D2D8"); STEEL_D = C("93A5AE"); STEEL_L = C("EDF3F5")
COFFEE = C("6B3E22"); COFFEE_L = C("8A5A33"); FOAM = C("FFF7E8")
INK = C("3A2A1C"); WHITE = C("FFFFFF"); SUN = C("FFC94D")
SKY = C("FFD9A0"); LEAF = C("5E9C59"); LEAF_D = C("477C44")


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w * SS, h * SS
        self.buf = bytearray(self.w * self.h * 3)

    def span(self, y, x0, x1, col, alpha=255):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0)); x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 255:
            self.buf[i:i + n * 3] = bytes(col) * n
        else:
            a = alpha / 255.0
            for k in range(n):
                j = i + k * 3
                self.buf[j] = int(self.buf[j] * (1 - a) + col[0] * a)
                self.buf[j + 1] = int(self.buf[j + 1] * (1 - a) + col[1] * a)
                self.buf[j + 2] = int(self.buf[j + 2] * (1 - a) + col[2] * a)

    def rect(self, x, y, w, h, col, alpha=255):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self.span(yy, x * SS, (x + w) * SS - 1, col, alpha)

    def ellipse(self, cx, cy, rx, ry, col, alpha=255, y0=None, y1=None):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        lo = int(cy - ry) if y0 is None else max(int(cy - ry), int(y0 * SS))
        hi = int(cy + ry) if y1 is None else min(int(cy + ry), int(y1 * SS))
        for y in range(lo, hi + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, col, alpha)

    def ring(self, cx, cy, rx, ry, thick, col, alpha=255):
        cx, cy, rx, ry, thick = cx * SS, cy * SS, rx * SS, ry * SS, thick * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            irx, iry = rx - thick, ry - thick
            ti = (y - cy) / iry if iry > 0 else 2
            if abs(ti) < 1:
                idx = irx * math.sqrt(1 - ti * ti)
                self.span(y, cx - dx, cx - idx, col, alpha)
                self.span(y, cx + idx, cx + dx, col, alpha)
            else:
                self.span(y, cx - dx, cx + dx, col, alpha)

    def polygon(self, pts, col, alpha=255):
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(p)):
                x0, y0 = p[i]; x1, y1 = p[(i + 1) % len(p)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], col, alpha)

    def capsule(self, x0, y0, x1, y1, r, col, alpha=255):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS / 2))
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, col, alpha)

    def curve(self, pts, r0, r1, col, alpha=255):
        # quadratic bezier through 3 points, tapered radius
        (ax, ay), (bx, by), (cx, cy) = pts
        for i in range(241):
            t = i / 240
            x = (1 - t) ** 2 * ax + 2 * (1 - t) * t * bx + t * t * cx
            y = (1 - t) ** 2 * ay + 2 * (1 - t) * t * by + t * t * cy
            self.ellipse(x, y, r0 + (r1 - r0) * t, r0 + (r1 - r0) * t, col, alpha)

    def heart(self, cx, cy, sx, sy, col, shear=0.0, lopsided=1.0, alpha=255,
              clip=None):
        # implicit heart, sheared + one lobe bigger => hilariously crooked
        for py in range(int((cy - sy * 1.25) * SS), int((cy + sy * 1.25) * SS) + 1):
            y = (py / SS - cy) / sy          # heart space, y down
            yy = -y + 0.18                    # flip so point faces down
            runs = []
            x_lo = x_hi = None
            for px in range(int((cx - sx * 1.7) * SS), int((cx + sx * 1.7) * SS) + 1):
                x = (px / SS - cx) / sx - shear * y
                if x < 0:
                    x /= lopsided
                v = (x * x + yy * yy - 1) ** 3 - x * x * yy ** 3
                if clip is not None:
                    ex, ey, erx, ery = clip
                    if ((px / SS - ex) / erx) ** 2 + ((py / SS - ey) / ery) ** 2 > 1:
                        v = 1
                if v <= 0:
                    if x_lo is None:
                        x_lo = px
                    x_hi = px
                elif x_lo is not None:
                    runs.append((x_lo, x_hi))   # keep the notch between lobes
                    x_lo = x_hi = None
            if x_lo is not None:
                runs.append((x_lo, x_hi))
            for lo, hi in runs:
                self.span(py, lo, hi, col, alpha)

    def downscale_png(self):
        w, h = self.w // SS, self.h // SS
        rows = []
        for y in range(h):
            row = bytearray(w * 3)
            for x in range(w):
                acc = [0, 0, 0]
                for dy in range(SS):
                    base = ((y * SS + dy) * self.w + x * SS) * 3
                    for dx in range(SS):
                        j = base + dx * 3
                        acc[0] += self.buf[j]; acc[1] += self.buf[j + 1]; acc[2] += self.buf[j + 2]
                n = SS * SS
                row[x * 3:x * 3 + 3] = bytes((acc[0] // n, acc[1] // n, acc[2] // n))
            rows.append(b"\x00" + bytes(row))
        raw = b"".join(rows)

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


FONT = {
    "F": ["11111", "10000", "11110", "10000", "10000", "10000", "10000"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def text(cv, s, x, y, scale, col):
    cx = x
    for ch in s:
        glyph = FONT[ch]
        for gy, line in enumerate(glyph):
            for gx, bit in enumerate(line):
                if bit == "1":
                    cv.rect(cx + gx * scale, y + gy * scale, scale, scale, col)
        cx += 6 * scale
    return cx - x


def draw(cv):
    # ---- background: warm wall gradient
    for y in range(H):
        t = y / H
        col = tuple(int(CREAM[i] * (1 - t) + PEACH[i] * t) for i in range(3))
        cv.rect(0, y, W, 1, col)
    # bunting across the top
    for i in range(9):
        x = 40 + i * 112
        sag = 26 * math.sin(i / 8 * math.pi)
        cv.polygon([(x, 6 + sag), (x + 62, 14 + sag), (x + 31, 74 + sag)],
                   [RED, TEAL_L, SUN, PINK][i % 4])
    cv.curve([(0, 4), (512, 66), (1024, 4)], 3, 3, WOOD_D)

    # ---- arched sunrise window, left
    cv.ellipse(196, 268, 150, 150, WOOD)
    cv.rect(46, 268, 300, 330, WOOD)
    cv.ellipse(196, 268, 132, 132, SKY)
    cv.rect(64, 268, 264, 312, SKY)
    cv.ellipse(150, 330, 62, 62, SUN)                       # rising sun
    cv.ellipse(148, 532, 88, 56, LEAF_D)                    # hills
    cv.ellipse(262, 552, 72, 48, LEAF)
    cv.rect(188, 136, 16, 444, WOOD)                        # mullions
    cv.rect(64, 356, 264, 14, WOOD)
    cv.rect(30, 592, 332, 26, WOOD_L)                       # sill
    cv.ellipse(96, 578, 26, 20, RED)                        # sill plant pot
    for dx, dy in ((-20, -34), (0, -48), (20, -34), (-10, -56), (12, -58)):
        cv.ellipse(96 + dx, 578 + dy, 15, 22, LEAF)

    # (right wall left clear for the sign and the drifting Zzz)

    # ---- hanging lamp
    cv.rect(596, 0, 6, 92, INK)
    cv.polygon([(548, 150), (650, 150), (618, 92), (580, 92)], TEAL_D)
    cv.ellipse(599, 158, 34, 16, SUN)
    cv.ellipse(599, 190, 120, 60, SUN, alpha=46)            # glow

    # ---- counter
    cv.rect(0, 806, W, 218, WOOD)
    cv.rect(0, 786, W, 30, WOOD_L)
    for x in range(70, W, 150):
        cv.rect(x, 836, 8, 170, WOOD_D, alpha=120)
    cv.ellipse(430, 812, 260, 26, INK, alpha=52)            # owl shadow

    # ================= OWL =================
    # ruffled ear tufts (zigzag feathers, one flopped)
    cv.polygon([(268, 300), (238, 196), (292, 238), (286, 168), (340, 232),
                (352, 182), (382, 262)], BROWN_D)
    cv.polygon([(592, 300), (636, 214), (586, 242), (604, 176), (548, 236),
                (530, 196), (492, 262)], BROWN_D)
    cv.capsule(438, 266, 424, 224, 10, BROWN_D)             # stray cowlick
    cv.capsule(424, 224, 454, 210, 8, BROWN_D)
    # body
    cv.ellipse(430, 540, 238, 292, BROWN)
    cv.ellipse(430, 540, 238, 292, BROWN_L, alpha=0)        # (kept flat)
    # feather speckles on the sides
    for sx, sy in ((250, 470), (238, 560), (262, 650), (610, 470), (622, 560), (598, 650)):
        cv.ellipse(sx, sy, 17, 26, BROWN_D, alpha=150)
    # belly
    cv.ellipse(430, 668, 152, 178, BELLY)
    # face disc
    cv.ellipse(430, 416, 184, 158, FACE)
    cv.ellipse(338, 392, 96, 104, FACE)
    cv.ellipse(522, 392, 96, 104, FACE)
    # cheeks
    cv.ellipse(292, 492, 40, 24, PINK, alpha=200)
    cv.ellipse(568, 492, 40, 24, PINK, alpha=200)

    # left eye: half-shut, lid drooping, lash line sagging
    cv.ellipse(348, 414, 58, 62, WHITE)
    cv.ellipse(362, 438, 27, 30, INK)                       # pupil peeking low
    cv.ellipse(372, 428, 9, 9, WHITE)
    cv.ellipse(348, 414, 60, 64, BROWN_L, y1=436)           # heavy lid
    cv.curve([(292, 428), (348, 452), (404, 428)], 7, 7, INK)
    cv.capsule(300, 438, 282, 452, 5, INK)                  # lashes
    cv.capsule(396, 438, 414, 452, 5, INK)
    # right eye: open, earnest, looking down-right at the mug
    cv.ellipse(512, 414, 58, 62, WHITE)
    cv.ellipse(534, 440, 28, 32, INK)
    cv.ellipse(545, 428, 10, 10, WHITE)
    cv.ellipse(512, 414, 60, 64, BROWN_L, y1=392)           # droopy top lid
    cv.curve([(456, 396), (512, 378), (568, 396)], 7, 7, INK)
    # sleepy brows, tilted with effort
    cv.curve([(296, 338), (348, 322), (402, 344)], 9, 9, BROWN_D)
    cv.curve([(460, 330), (514, 316), (566, 336)], 9, 9, BROWN_D)
    # beak, small and determined; tongue tip of concentration
    cv.polygon([(398, 478), (462, 478), (430, 524)], ORANGE)
    cv.polygon([(414, 506), (446, 506), (430, 540)], PINK)

    # ---- apron
    cv.capsule(348, 562, 356, 600, 8, TEAL_D)               # neck straps
    cv.capsule(512, 562, 504, 600, 8, TEAL_D)
    cv.polygon([(322, 592), (538, 592), (586, 852), (274, 852)], TEAL)
    cv.polygon([(322, 592), (538, 592), (548, 648), (312, 648)], TEAL_L)
    cv.rect(368, 716, 124, 96, TEAL_D)                      # pocket
    cv.rect(368, 716, 124, 18, TEAL_L)
    cv.heart(430, 770, 26, 26, FOAM, shear=0.12, lopsided=1.25)
    cv.capsule(282, 690, 196, 716, 10, TEAL_D)              # waist tie bow
    cv.polygon([(196, 716), (150, 684), (158, 742)], TEAL_D)
    cv.polygon([(196, 716), (156, 756), (206, 762)], TEAL_D)
    # name tag with tiny heart
    cv.rect(486, 610, 66, 40, FOAM)
    cv.heart(519, 630, 15, 15, RED, shear=0.1, lopsided=1.2)

    # left wing hanging limp with sleepiness
    cv.ellipse(222, 636, 52, 128, BROWN_D)
    cv.ellipse(222, 700, 40, 84, BROWN)
    for i in range(3):
        cv.capsule(200 + i * 22, 742, 196 + i * 22, 778, 7, BROWN_D)
    # feet on the counter
    cv.ellipse(348, 838, 52, 20, ORANGE)
    cv.ellipse(512, 838, 52, 20, ORANGE)
    for fx in (322, 348, 374, 486, 512, 538):
        cv.capsule(fx, 844, fx - 4, 862, 7, ORANGE)

    # ================= PITCHER + POUR =================
    # right wing stretched out, holding the pitcher with great care
    cv.capsule(596, 612, 692, 566, 40, BROWN_D)
    cv.capsule(596, 612, 692, 566, 30, BROWN)
    # pitcher body, tilted toward the mug
    cv.polygon([(676, 470), (792, 512), (756, 648), (664, 620)], STEEL)
    cv.polygon([(676, 470), (724, 484), (706, 634), (664, 620)], STEEL_L)
    cv.polygon([(792, 512), (756, 648), (724, 640), (752, 520)], STEEL_D)
    cv.ellipse(734, 490, 62, 20, STEEL_D)                   # rim
    cv.ellipse(734, 490, 50, 14, FOAM)                      # milk inside
    cv.polygon([(784, 500), (836, 540), (788, 556)], STEEL)  # spout
    cv.ring(662, 548, 34, 46, 13, STEEL_D)                  # handle
    cv.ellipse(692, 566, 30, 34, BROWN_D)                   # wing grip over handle
    for i in range(3):
        cv.capsule(676 + i * 18, 592, 672 + i * 18, 616, 6, BROWN_D)
    # a wobbly droplet escaping sideways -- he is very sleepy
    cv.ellipse(852, 596, 10, 15, FOAM)
    cv.ellipse(876, 640, 7, 11, FOAM)
    # the milk stream: thin, wavy, landing off-centre
    cv.curve([(828, 548), (806, 646), (772, 726)], 9, 5, FOAM)
    cv.curve([(828, 548), (820, 640), (788, 724)], 4, 3, WHITE)

    # ================= MUG + CROOKED HEART =================
    cv.ellipse(800, 972, 210, 30, INK, alpha=60)            # shadow
    cv.ellipse(800, 956, 196, 34, FOAM)                     # saucer
    cv.ellipse(800, 950, 150, 24, C("EAD9BC"))
    cv.ring(972, 838, 52, 72, 26, RED)                      # handle
    cv.polygon([(632, 724), (936, 724), (916, 946), (652, 946)], RED)
    cv.polygon([(632, 724), (700, 724), (690, 946), (652, 946)], C("D96A5C"))
    cv.ellipse(784, 724, 152, 44, C("A93E33"))              # rim
    cv.ellipse(784, 724, 140, 38, COFFEE)                   # coffee surface
    cv.ellipse(720, 712, 66, 16, COFFEE_L, alpha=160)
    # THE crooked heart: sheared, one lobe huge, sliding off-centre,
    # with a foam splodge where the stream actually landed
    cv.heart(790, 726, 52, 32, FOAM, shear=0.35, lopsided=1.4,
             clip=(784, 724, 138, 36))
    cv.ring(784, 724, 147, 41, 8, C("A93E33"))              # rim clips the foam
    cv.ellipse(872, 744, 17, 7, FOAM, alpha=220)
    cv.ellipse(696, 744, 12, 6, FOAM, alpha=190)
    # foam drip escaping down the mug front
    cv.curve([(676, 730), (668, 790), (676, 836)], 10, 7, FOAM)
    cv.ellipse(676, 846, 11, 14, FOAM)
    # one faint steam curl, well away from the milk stream
    pts = [(902 + 13 * math.sin(i / 9 * 3.4), 686 - i * 10) for i in range(8)]
    for i in range(len(pts) - 1):
        cv.capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                   6, WHITE, alpha=130)

    # ---- chalkboard sign: the gag's caption
    cv.rect(668, 92, 322, 104, WOOD_D)
    cv.rect(682, 106, 294, 76, C("33524B"))
    text(cv, "FIRST DAY!", 690, 128, 5, FOAM)
    cv.capsule(706, 86, 724, 60, 4, WOOD_D)
    cv.capsule(950, 86, 932, 60, 4, WOOD_D)

    # ---- floating Zzz drifting from the sleepy head
    text(cv, "Z", 632, 332, 7, TEAL_D)
    text(cv, "Z", 694, 276, 10, TEAL)
    text(cv, "Z", 774, 208, 13, TEAL_L)
    # tiny sparkles of effort near the pour
    for sx, sy in ((884, 500), (916, 566), (640, 430)):
        cv.polygon([(sx, sy - 18), (sx + 5, sy - 5), (sx + 18, sy), (sx + 5, sy + 5),
                    (sx, sy + 18), (sx - 5, sy + 5), (sx - 18, sy), (sx - 5, sy - 5)], SUN)


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H)
    draw(cv)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(cv.downscale_png())


if __name__ == "__main__":
    main()
