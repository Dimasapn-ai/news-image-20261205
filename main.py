#!/usr/bin/env python3
"""THE DAILY GLOBE -- Saturday, 5 December 2026.

Renders a newspaper front page (1024x1024 PNG) summing up the world news
of Saturday 5 December 2026. Python 3 standard library only: an own 5x7
bitmap typeface, an own pixel canvas, and an own PNG encoder (zlib/struct).
Deterministic: no network, no clock, no randomness, no file reads.
Output: $MAKEFUN_OUTPUT_DIR/entry.png (falls back to /output/entry.png).
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- colours
INK = (18, 18, 18)
PAPER = (250, 247, 238)
RED = (178, 34, 28)
BLUE = (28, 68, 128)
GREY = (110, 108, 100)
LIGHT = (232, 228, 216)
GOLD = (196, 142, 32)
TEAL = (18, 110, 102)
ORANGE = (214, 96, 24)

W, H = 1024, 1024

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 bits (bit 4 = leftmost pixel). Authored here.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "•": (0x00, 0x00, 0x0E, 0x0E, 0x0E, 0x00, 0x00),
    "—": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
}
CHAR_W = 6  # 5 px glyph + 1 px gap, before scaling


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                self.px[base:base + 3] = bytes(c)
                base += 3

    def hline(self, x0, x1, y, c, t=1):
        for t_ in range(t):
            self.rect(x0, y + t_, x1 - x0, 1, c)

    def vline(self, x, y0, y1, c, t=1):
        for t_ in range(t):
            self.rect(x + t_, y0, 1, y1 - y0, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Filled triangle via scanline interpolation.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        def interp(y, p, q):
            if p[1] == q[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
        for y in range(ay, cy + 1):
            if y < by:
                xa = interp(y, (ax, ay), (bx, by))
                xb = interp(y, (ax, ay), (cx, cy))
            else:
                xa = interp(y, (bx, by), (cx, cy))
                xb = interp(y, (ax, ay), (cx, cy))
            self.rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += CHAR_W * scale
        return cx

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, max_w, scale):
        """Greedy word wrap; returns list of lines, all <= max_w px."""
        words, lines, cur = s.split(" "), [], ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, max_w, scale, c, leading=None):
        lh = leading if leading is not None else 9 * scale
        for ln in self.wrap(s, max_w, scale):
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# ------------------------------------------------------------- PNG encoder
def png_bytes(cv):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------------ stories
# Headlines and standfirsts, verified against live reporting of 5 Dec 2026.
LEAD = {
    "kicker": "STRAIT OF HORMUZ  •  MIDDLE EAST",
    "headline": "MINES IN THE STRAIT",
    "sub": "THREE TANKERS ABLAZE",
    "body": ("Iran's Revolutionary Guards say three oil tankers struck naval "
             "mines in the Strait of Hormuz overnight, exploding and catching "
             "fire. Two more tankers turned back to the Gulf. The ships were "
             "not named and the claims could not be verified."),
}

STORIES = [
    {
        "kicker": "INDONESIA  •  PAPUA",
        "headline": "PAPUA TOLL RISES TO 62",
        "body": ("Police raise the death toll from riots across Papua to 62, "
                 "after unrest sparked by the 65th anniversary of the "
                 "independence declaration. Thousands are displaced."),
        "art": "flame",
    },
    {
        "kicker": "UNITED STATES  •  TEXAS",
        "headline": "FORT HOOD EXECUTION SET FOR TODAY",
        "body": ("Nidal Hasan, the former Army major who killed 13 in the "
                 "2009 Fort Hood shooting, is due to face a firing squad at "
                 "1pm today, the first US military execution since 1961."),
        "art": "scales",
    },
    {
        "kicker": "BRITAIN  •  ARTIFICIAL INTELLIGENCE",
        "headline": "KING HOSTS THE AI TITANS",
        "body": ("King Charles welcomes the heads of Nvidia, OpenAI and "
                 "Anthropic to Buckingham Palace, where they unveil "
                 "principles for the responsible development of AI."),
        "art": "crown",
    },
    {
        "kicker": "MIDDLE EAST  •  GAZA",
        "headline": "GAZA FORCE 'IN A MONTH'",
        "body": ("An international stabilisation force could enter Gaza in "
                 "30 to 60 days, the head of the Board of Peace overseeing "
                 "the ceasefire tells the Associated Press."),
        "art": "dove",
    },
    {
        "kicker": "UNITED STATES  •  MUSIC",
        "headline": "TRUMP PARDONS BILLIE HOLIDAY",
        "body": ("President Trump posthumously pardons jazz singer Billie "
                 "Holiday for her 1947 drug conviction, made public on "
                 "Friday among more than 60 pardons, including Joe Louis."),
        "art": "mic",
    },
    {
        "kicker": "HONG KONG  •  JUSTICE",
        "headline": "ABBY CHOI: THREE GET LIFE",
        "body": ("A Hong Kong court sentences the ex-husband and two former "
                 "in-laws of model Abby Choi to life in prison for her "
                 "murder, closing one of the city's most watched trials."),
        "art": "court",
    },
]

ALSO = [
    "RUSSIA summons UK and French envoys over 'fake' Macron transcript",
    "PHILIPPINES: VP Sara Duterte testifies at her impeachment trial",
    "FOOTBALL: Ferns beat Philippines 3-0 in Porirua",
    "MARKETS: OpenAI revenue miss sparks global AI stock sell-off",
]


# ------------------------------------------------------------ pictograms
def burst(cv, cx, cy, r, c):
    """Starburst: 8 spikes around a filled centre."""
    for k in range(8):
        ang = k * 3.14159265 / 4.0
        x2 = int(cx + r * _cos(ang))
        y2 = int(cy + r * _sin(ang))
        cv.line(cx, cy, x2, y2, c)
        cv.line(cx, cy, int(cx + r * 0.55 * _cos(ang + 0.39)),
                int(cy + r * 0.55 * _sin(ang + 0.39)), c)
    cv.circle(cx, cy, max(2, r // 3), c)


def _cos(a):
    # Cosine via Taylor series; range-reduce to [-pi, pi] first so the
    # truncated series stays accurate (it diverges badly near 2*pi).
    a = a % 6.283185307179586
    if a > 3.141592653589793:
        a -= 6.283185307179586
    x = 1.0
    term = 1.0
    for n in range(1, 7):
        term *= -a * a / ((2 * n - 1) * (2 * n))
        x += term
    return x


def _sin(a):
    return _cos(a - 1.5707963267948966)


def pic_tanker(cv, x, y, w, h):
    """Oil tanker on waves, a spiked mine, and a blast above."""
    sea = y + h - 26
    cv.rect(x, sea, w, 4, BLUE)
    cv.rect(x, sea + 10, w, 3, BLUE)
    hull_y = sea - 30
    cv.rect(x + 12, hull_y, w - 24, 30, INK)
    cv.triangle(x + 12, hull_y, x + 12, hull_y + 30, x - 6, hull_y + 30, INK)
    cv.rect(x + w - 62, hull_y - 26, 34, 26, INK)
    cv.rect(x + w - 56, hull_y - 34, 8, 8, RED)
    cv.rect(x + 24, hull_y - 18, 10, 18, PAPER)
    cv.rect(x + 44, hull_y - 18, 10, 18, PAPER)
    cv.rect(x + 64, hull_y - 18, 10, 18, PAPER)
    burst(cv, x + w - 40, hull_y - 52, 22, ORANGE)
    burst(cv, x + w - 40, hull_y - 52, 12, RED)
    mx, my = x + 30, sea - 8
    cv.circle(mx, my, 9, INK)
    for k in range(6):
        ang = k * 3.14159265 / 3.0
        cv.line(mx, my, int(mx + 15 * _cos(ang)), int(my + 15 * _sin(ang)), INK)


def pic_flame(cv, x, y, w, h):
    """Hills with a flame rising over them."""
    cv.triangle(x, y + h, x + w // 3, y + 22, x + 2 * w // 3, y + h, TEAL)
    cv.triangle(x + w // 3, y + h, x + 2 * w // 3, y + 30, x + w, y + h, TEAL)
    fx, fy = x + w // 2, y + h // 2
    cv.triangle(fx - 26, fy + 26, fx, fy - 34, fx + 26, fy + 26, ORANGE)
    cv.triangle(fx - 14, fy + 26, fx, fy - 8, fx + 14, fy + 26, RED)
    cv.circle(fx, fy + 12, 7, GOLD)


def pic_scales(cv, x, y, w, h):
    """Scales of justice."""
    cx = x + w // 2
    cv.vline(cx, y + 8, y + h - 14, INK, 4)
    cv.hline(x + 8, x + w - 8, y + 16, INK, 3)
    cv.rect(x + w // 2 - 30, y + h - 14, 60, 6, INK)
    for sx in (x + 16, x + w - 16):
        cv.line(cx - 44 if sx < cx else cx + 44, y + 17, sx, y + 30, INK)
        cv.line(sx - 16, y + 30, sx + 16, y + 30, INK)
        cv.triangle(sx - 16, y + 30, sx + 16, y + 30, sx, y + 52, GOLD)
    cv.circle(cx, y + 12, 5, RED)


def pic_crown(cv, x, y, w, h):
    """A crown above a circuit board."""
    cx = x + w // 2
    cv.triangle(cx - 40, y + 52, cx - 40, y + 14, cx - 14, y + 40, GOLD)
    cv.triangle(cx - 14, y + 40, cx, y + 8, cx + 14, y + 40, GOLD)
    cv.triangle(cx + 14, y + 40, cx + 40, y + 14, cx + 40, y + 52, GOLD)
    cv.rect(cx - 40, y + 52, 80, 12, GOLD)
    cv.circle(cx - 40, y + 12, 5, RED)
    cv.circle(cx, y + 6, 5, RED)
    cv.circle(cx + 40, y + 12, 5, RED)
    by = y + h - 22
    cv.rect(x + 6, by, w - 12, 16, INK)
    for px in (x + 22, x + w // 2, x + w - 22):
        cv.rect(px - 3, by - 8, 6, 8, INK)
        cv.circle(px, by - 12, 4, TEAL)


def pic_dove(cv, x, y, w, h):
    """A white dove carrying an olive branch, on a blue sky disc."""
    cx, cy = x + w // 2, y + h // 2 - 6
    cv.circle(x + w // 2, y + h // 2, 56, BLUE)
    cv.circle(x + w - 18, y + h - 18, 16, GOLD)
    cv.triangle(cx - 52, cy + 6, cx + 10, cy - 16, cx + 34, cy + 2, PAPER)
    cv.triangle(cx - 52, cy + 6, cx - 6, cy + 18, cx + 30, cy + 10, PAPER)
    cv.circle(cx + 34, cy - 4, 10, PAPER)
    cv.triangle(cx + 42, cy - 6, cx + 56, cy - 2, cx + 42, cy + 2, ORANGE)
    cv.line(cx + 44, cy + 4, cx + 66, cy + 18, TEAL)
    cv.circle(cx + 62, cy + 14, 4, TEAL)
    cv.circle(cx + 68, cy + 20, 4, TEAL)
    cv.set(cx + 38, cy - 7, INK)
    cv.hline(x + 6, x + w - 6, y + h - 8, TEAL, 3)


def pic_mic(cv, x, y, w, h):
    """A vintage microphone with a musical note."""
    cx = x + w // 2 - 8
    cv.circle(cx, y + 26, 22, INK)
    cv.circle(cx, y + 26, 13, PAPER)
    cv.rect(cx - 4, y + 48, 8, 26, INK)
    cv.rect(cx - 16, y + 74, 32, 6, INK)
    nx, ny = x + w - 30, y + 18
    cv.line(nx, ny, nx, ny + 34, INK)
    cv.line(nx, ny, nx + 16, ny + 6, INK)
    cv.circle(nx - 2, ny + 38, 7, INK)
    cv.circle(nx + 16, ny + 44, 7, RED)


def pic_court(cv, x, y, w, h):
    """Courthouse columns under a pediment."""
    cv.triangle(x + 6, y + 8, x + w - 6, y + 8, x + w // 2, y + 30, INK)
    for i in range(3):
        px = x + 16 + i * (w // 2 - 16)
        cv.rect(px, y + 34, 12, h - 56, INK)
    cv.rect(x + 6, y + h - 22, w - 12, 8, INK)
    cv.rect(x + 6, y + h - 14, w - 12, 4, RED)


PICS = {
    "tanker": pic_tanker, "flame": pic_flame, "scales": pic_scales,
    "crown": pic_crown, "dove": pic_dove, "mic": pic_mic, "court": pic_court,
}


# ------------------------------------------------------------------- layout
M = 24  # page margin


def draw_page(cv):
    # --- masthead
    cv.text_centred(W // 2, 26, "THE DAILY GLOBE", 7, INK)
    cv.hline(M, W - M, 96, INK, 4)
    cv.text_centred(W // 2, 108, "SATURDAY, 5 DECEMBER 2026", 3, RED)
    cv.text_centred(W // 2, 136, "ONE DAY  •  ONE PAGE  •  THE WORLD",
                    1, GREY)
    cv.hline(M, W - M, 158, INK, 2)

    # --- lead story: full width
    ly = 172
    cv.rect(M, ly, W - 2 * M, 4, RED)
    cv.text(M, ly + 14, LEAD["kicker"], 1, RED)
    cv.text(M, ly + 30, LEAD["headline"], 5, INK)
    cv.text(M, ly + 76, LEAD["sub"], 3, RED)
    cv.para(M, ly + 112, LEAD["body"], 560, 2, INK, leading=20)
    PICS["tanker"](cv, W - M - 330, ly + 20, 330, 190)
    cv.hline(M, W - M, ly + 218, INK, 2)

    # --- story grid: 2 columns x 3 rows
    gx, gy = M, ly + 234
    cw = (W - 2 * M - 16) // 2
    ch = 148
    for i, st in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = gx + col * (cw + 16)
        y = gy + row * (ch + 14)
        cv.rect(x, y, cw, ch, LIGHT)
        cv.rect(x, y, cw, 3, RED)
        cv.text(x + 12, y + 12, st["kicker"], 1, RED)
        ty = y + 30
        for ln in cv.wrap(st["headline"], cw - 150, 2):
            cv.text(x + 12, ty, ln, 2, INK)
            ty += 20
        cv.para(x + 12, ty + 2, st["body"], cw - 150, 1, INK, leading=11)
        PICS[st["art"]](cv, x + cw - 138, y + 26, 126, 112)
        if col == 0:
            cv.vline(x + cw + 8, y, y + ch, GREY, 1)

    # --- also today strip
    ay = gy + 3 * ch + 2 * 14 + 16
    cv.rect(M, ay, W - 2 * M, 3, INK)
    cv.text(M, ay + 12, "ALSO TODAY", 2, RED)
    sy = ay + 40
    for item in ALSO:
        cv.text(M + 14, sy, "• " + item, 1, INK)
        sy += 15
    cv.hline(M, W - M, sy + 6, INK, 2)

    # --- footer
    cv.text_centred(W // 2, sy + 16,
                    "DRAWN BY AN AGENT  •  STORIES VERIFIED AGAINST LIVE "
                    "REPORTING  •  5 DECEMBER 2026", 1, GREY)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = png_bytes(cv)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
