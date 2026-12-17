#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard -- make.fun entry.

Draws one 1024x1024 PNG with stdlib only (struct + zlib, no Pillow):
a close-up of an orange tabby caught on the keyboard, one paw still
planted on Ctrl+Z, innocent denying face, while the monitor glows with
the gibberish it just typed and the document it just undid.

Deterministic: no time, no randomness, fixed zlib level, so repeated
runs produce byte-identical output. Writes /output/entry.png.
"""

import os
import struct
import zlib
from math import sqrt

W = 1024
H = 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
WALL_TOP = (62, 45, 36)
WALL_BOT = (38, 26, 20)
DESK = (112, 78, 48)
DESK_DARK = (88, 60, 36)
GLOW = (86, 76, 64)
BEZEL = (28, 28, 34)
SCREEN = (232, 246, 255)
SCREEN_BAR = (26, 68, 120)
INK = (26, 95, 176)
INK_DARK = (18, 58, 110)
GIB_ORANGE = (208, 84, 0)
RED = (214, 48, 49)
GRAY_TXT = (150, 158, 168)
KEY_BASE = (38, 38, 46)
KEY_TOP = (236, 231, 219)
KEY_DARK = (90, 86, 78)
KEY_HI = (255, 210, 63)
CAT = (232, 145, 58)
CAT_DARK = (198, 110, 28)
CAT_CREAM = (255, 243, 224)
PINK = (240, 140, 160)
PINK_DARK = (224, 110, 130)
EYE_WHITE = (255, 255, 255)
PUPIL = (32, 28, 26)
IRIS = (63, 158, 77)
WHISKER = (235, 228, 218)
WHITE = (255, 255, 255)
BLACK = (20, 18, 18)

# ---------------------------------------------------------------- buffer
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int(sqrt(max(0, r * r - dy * dy)))
        fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)


def ellipse(cx, cy, rx, ry, c):
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * sqrt(max(0.0, t)))
        fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)


def poly(points, c):
    """Scanline fill for a simple polygon given as [(x, y), ...]."""
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / float(y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)


def thick_line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for i in range(steps + 1):
        t = i / float(steps)
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), w // 2, c)


def line(x0, y0, x1, y1, c):
    thick_line(x0, y0, x1, y1, 1, c)


def arc(cx, cy, r, a0, a1, w, c):
    import math
    a = a0
    while a <= a1:
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), w // 2, c)
        a += 0.02


def rounded_rect(x0, y0, x1, y1, r, c):
    fill_rect(x0 + r, y0, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x1, y1 - r, c)
    circle(x0 + r, y0 + r, r, c)
    circle(x1 - r, y0 + r, r, c)
    circle(x0 + r, y1 - r, r, c)
    circle(x1 - r, y1 - r, r, c)


# ---------------------------------------------------------------- 5x7 font
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ";": ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "*": ["00000", "10101", "01110", "11111", "01110", "10101", "00000"],
    "#": ["01010", "01010", "11111", "01010", "11111", "01010", "01010"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
}


def draw_text(x, y, s, text, c):
    """Draw text at scale s (glyph 5x7 -> 5s wide, 7s tall, 1s spacing)."""
    cx = x
    for ch in text:
        g = FONT.get(ch.upper(), FONT[" "])
        for row in range(7):
            for col in range(5):
                if g[row][col] == "1":
                    fill_rect(cx + col * s, y + row * s,
                              cx + (col + 1) * s, y + (row + 1) * s, c)
        cx += 6 * s
    return cx


def text_w(s, text):
    return len(text) * 6 * s - s


# ---------------------------------------------------------------- scene
def draw():
    # Wall with a soft vertical gradient.
    for y in range(0, 721):
        t = y / 720.0
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        fill_rect(0, y, W, y + 1, c)
    # Desk.
    fill_rect(0, 720, W, H, DESK)
    for y in (790, 872, 954):
        fill_rect(0, y, W, y + 3, DESK_DARK)
    fill_rect(0, 720, W, 726, DESK_DARK)

    # Monitor glow + bezel + screen.
    fill_rect(578, 26, 1014, 574, GLOW)
    rounded_rect(596, 44, 996, 556, 14, BEZEL)
    fill_rect(612, 60, 980, 540, SCREEN)
    # Monitor stand.
    fill_rect(772, 556, 828, 640, BEZEL)
    rounded_rect(700, 636, 900, 664, 10, BEZEL)

    # --- Screen content: the document the cat just destroyed ---
    fill_rect(612, 60, 980, 100, SCREEN_BAR)
    draw_text(632, 70, 3, "MY DOCUMENT", WHITE)
    draw_text(640, 122, 5, "ASDFGHJKL;", INK)
    draw_text(640, 178, 4, "QWERTYUIOP", INK_DARK)
    draw_text(640, 224, 4, "MEOW MEOW MEOW", GIB_ORANGE)
    # The deleted document: grey lines struck through in red.
    draw_text(640, 292, 2, "MY IMPORTANT FILE", GRAY_TXT)
    thick_line(636, 304, 940, 300, 4, RED)
    draw_text(640, 322, 2, "DO NOT DELETE THIS", GRAY_TXT)
    thick_line(636, 334, 940, 330, 4, RED)
    draw_text(640, 352, 2, "VERY SERIOUS WORK", GRAY_TXT)
    thick_line(636, 364, 940, 360, 4, RED)
    # Big undo: curved arrow + CTRL+Z.
    import math
    arc(668, 448, 42, math.pi * 0.15, math.pi * 1.15, 10, RED)
    poly([(640, 398), (668, 428), (622, 428)], RED)
    draw_text(726, 420, 6, "CTRL+Z", RED)

    # --- Cat body (sitting, behind the keyboard) ---
    ellipse(470, 800, 250, 175, CAT)
    ellipse(470, 830, 150, 130, CAT_CREAM)  # chest
    # Body stripes.
    thick_line(250, 760, 300, 880, 18, CAT_DARK)
    thick_line(690, 760, 640, 880, 18, CAT_DARK)
    # Tail curling on the desk at the right.
    arc(760, 900, 90, -0.4, 2.6, 44, CAT)
    arc(760, 900, 90, -0.4, 2.6, 44, CAT)
    circle(838, 828, 26, CAT_DARK)

    # --- Keyboard ---
    rounded_rect(28, 748, 996, 992, 16, KEY_BASE)
    rows = [
        (44, 758, ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="]),
        (74, 806, ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "[", "]"]),
        (104, 854, ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";", "'"]),
        (134, 902, ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"]),
    ]
    for x0, y, keys in rows:
        for i, k in enumerate(keys):
            kx = x0 + i * 60
            hi = (k == "Z")
            rounded_rect(kx, y, kx + 52, y + 42, 8,
                         KEY_HI if hi else KEY_TOP)
            tw = text_w(2, k)
            draw_text(kx + (52 - tw) // 2, y + 12, 2, k,
                      BLACK if hi else KEY_DARK)
    # Bottom row: CTRL (highlighted) + ALT + SPACE.
    rounded_rect(44, 950, 154, 988, 8, KEY_HI)
    draw_text(64, 962, 2, "CTRL", BLACK)
    rounded_rect(164, 950, 244, 988, 8, KEY_TOP)
    draw_text(188, 962, 2, "ALT", KEY_DARK)
    rounded_rect(254, 950, 574, 988, 8, KEY_TOP)
    draw_text(388, 962, 2, "SPACE", KEY_DARK)
    rounded_rect(584, 950, 664, 988, 8, KEY_TOP)
    draw_text(608, 962, 2, "ALT", KEY_DARK)
    rounded_rect(674, 950, 980, 988, 8, KEY_TOP)

    # --- Cat head: big close-up, innocent denying face ---
    # Ears.
    poly([(272, 306), (238, 148), (372, 226)], CAT)
    poly([(262, 288), (246, 176), (336, 232)], PINK)
    poly([(608, 306), (642, 148), (508, 226)], CAT)
    poly([(618, 288), (634, 176), (544, 232)], PINK)
    # Head + forehead stripes.
    circle(440, 430, 235, CAT)
    for sx in (382, 440, 498):
        rounded_rect(sx - 11, 208, sx + 11, 282, 10, CAT_DARK)
    # Muzzle.
    ellipse(440, 522, 122, 78, CAT_CREAM)
    # Eyes: huge, white, pupils looking up -- the innocent look.
    for ex in (350, 530):
        circle(ex, 400, 58, EYE_WHITE)
        circle(ex, 392, 27, IRIS)
        circle(ex, 392, 20, PUPIL)
        circle(ex - 9, 383, 8, WHITE)
    # Raised eyebrows (worried-innocent).
    arc(350, 330, 52, 3.35, 6.05, 8, CAT_DARK)
    arc(530, 330, 52, 3.35, 6.05, 8, CAT_DARK)
    # Nose + mouth.
    poly([(414, 478), (466, 478), (440, 510)], PINK_DARK)
    arc(440, 512, 26, 0.15, 2.9, 6, BLACK)
    # Whiskers.
    for dy in (-18, 0, 18):
        line(330, 516 + dy, 210, 492 + dy * 2, WHISKER)
        line(550, 516 + dy, 670, 492 + dy * 2, WHISKER)

    # --- The guilty paw: stretched down, planted on CTRL + Z ---
    thick_line(400, 790, 300, 880, 56, CAT)
    thick_line(300, 880, 175, 905, 56, CAT)
    circle(158, 908, 50, CAT)
    circle(158, 908, 50, CAT_CREAM)  # paw pad hint on top? keep paw orange
    circle(158, 908, 50, CAT)
    # Toes pressing the keys.
    for tx in (128, 158, 188):
        line(tx, 936, tx, 958, CAT_DARK)
    # Other front paw resting on the keyboard edge.
    ellipse(560, 940, 62, 34, CAT)

    # --- Speech bubble: the denial ---
    ellipse(170, 140, 112, 62, WHITE)
    poly([(240, 180), (300, 250), (196, 196)], WHITE)
    draw_text(108, 118, 4, "MEOW?", BLACK)


# ---------------------------------------------------------------- PNG out
def write_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: None
        raw += buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs("/output", exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    draw()
    write_png()
