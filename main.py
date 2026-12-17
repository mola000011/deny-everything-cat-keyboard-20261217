#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard -- make.fun picture entry.

Pure-stdlib (struct + zlib) deterministic renderer. Writes one 1024x1024
PNG to /output/entry.png: an orange tabby caught mid-crime, one paw still
planted on a giant yellow Ctrl+Z key, a "MEOW?" speech bubble, gibberish
glowing on the screen behind it, a crossed-out document and a big undo
arrow labelled CTRL+Z. No randomness, no clock, no input: every run
produces byte-identical output.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
WALL_TOP = (26, 20, 60)
WALL_BOTTOM = (10, 10, 34)
SCREEN = (14, 22, 64)
SCREEN_EDGE = (0, 200, 220)
ORANGE = (240, 140, 50)
ORANGE_DARK = (196, 96, 28)
STRIPE = (170, 74, 18)
PINK = (255, 170, 180)
PINK_DARK = (235, 120, 130)
YELLOW = (255, 214, 0)
BLACK = (20, 16, 14)
WHITE = (255, 255, 255)
RED = (235, 40, 40)
KEY_DARK = (34, 34, 48)
KEY_TOP = (58, 58, 78)
GIBBERISH_COLORS = [
    (0, 255, 140),
    (0, 220, 255),
    (255, 235, 80),
    (255, 120, 200),
    (180, 200, 255),
]

# ------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits ("1" = filled pixel).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}

# ------------------------------------------------------------ pixel buffer
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def rect(x0, y0, x1, y1, c):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / float(ry)
        dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
        x0 = int(cx - dx)
        x1 = int(cx + dx) + 1
        rect(x0, y, x1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def thick_line(x0, y0, x1, y1, t, c):
    length = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(length))
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s / steps
        y = y0 + (y1 - y0) * s / steps
        circle(int(round(x)), int(round(y)), max(1, t // 2), c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)


def text(s, x, y, scale, c):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT["?"])
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == "1":
                    rect(cx + col * scale, y + r * scale,
                         cx + (col + 1) * scale, y + (r + 1) * scale, c)
        cx += 6 * scale
    return cx


def text_width(s, scale):
    return len(s) * 6 * scale


# ------------------------------------------------- deterministic gibberish
def lcg(state):
    return (state * 1103515245 + 12345) & 0x7FFFFFFF


GIBBERISH_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#$%&@!?*="


def gibberish_row(state, length):
    out = []
    for _ in range(length):
        state = lcg(state)
        out.append(GIBBERISH_CHARS[state % len(GIBBERISH_CHARS)])
        state = lcg(state)
        if state % 9 == 0:
            out.append(" ")
    return "".join(out), state


# ------------------------------------------------------------------ scene
def draw_background():
    for y in range(H):
        t = y / float(H - 1)
        c = tuple(int(WALL_TOP[i] + (WALL_BOTTOM[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        rect(0, y, W, y + 1, c)


def draw_screen():
    rect(36, 28, 988, 648, SCREEN)
    # glowing edge
    rect(36, 28, 988, 36, SCREEN_EDGE)
    rect(36, 640, 988, 648, SCREEN_EDGE)
    rect(36, 28, 44, 648, SCREEN_EDGE)
    rect(980, 28, 988, 648, SCREEN_EDGE)


def draw_gibberish():
    state = 12345
    y = 62
    row = 0
    while y < 620:
        line, state = gibberish_row(state, 66)
        text(line, 64, y, 2, GIBBERISH_COLORS[row % len(GIBBERISH_COLORS)])
        y += 36
        row += 1


def draw_crossed_document():
    rect(78, 84, 312, 330, WHITE)
    rect(78, 84, 312, 90, BLACK)
    for i, yy in enumerate(range(112, 260, 26)):
        rect(98, yy, 292 - (i % 3) * 30, yy + 8, (150, 150, 160))
    text("DENIED", 100, 282, 3, RED)
    thick_line(90, 96, 300, 318, 14, RED)
    thick_line(300, 96, 90, 318, 14, RED)


def draw_undo_arrow():
    # black underlay, then yellow core: a big left-turn undo arrow
    thick_line(930, 470, 930, 300, 34, BLACK)
    thick_line(930, 300, 800, 300, 34, BLACK)
    thick_line(930, 470, 930, 300, 26, YELLOW)
    thick_line(930, 300, 800, 300, 26, YELLOW)
    poly([(712, 300), (782, 258), (782, 342)], BLACK)
    poly([(730, 300), (778, 266), (778, 334)], YELLOW)
    label = "CTRL+Z"
    text(label, 900 - text_width(label, 5), 500, 5, YELLOW)


def draw_cat():
    # shoulders peeking above the keyboard
    ellipse(470, 730, 270, 120, ORANGE_DARK)
    # ears (outer orange, inner pink)
    poly([(298, 336), (356, 176), (436, 306)], ORANGE)
    poly([(322, 312), (362, 216), (412, 296)], PINK)
    poly([(604, 306), (684, 176), (742, 336)], ORANGE)
    poly([(628, 296), (678, 216), (718, 312)], PINK)
    # head
    ellipse(470, 450, 215, 195, ORANGE)
    # forehead stripes
    thick_line(420, 288, 412, 336, 12, STRIPE)
    thick_line(470, 282, 470, 334, 12, STRIPE)
    thick_line(520, 288, 528, 336, 12, STRIPE)
    # cheek stripes
    thick_line(292, 470, 336, 462, 10, STRIPE)
    thick_line(292, 510, 336, 516, 10, STRIPE)
    thick_line(704, 462, 648, 470, 10, STRIPE)
    thick_line(704, 516, 648, 508, 10, STRIPE)
    # blush
    ellipse(330, 545, 32, 18, PINK)
    ellipse(610, 545, 32, 18, PINK)
    # wide innocent eyes, pupils slid sideways: the guilty look
    ellipse(385, 430, 52, 62, WHITE)
    ellipse(555, 430, 52, 62, WHITE)
    circle(402, 446, 21, BLACK)
    circle(572, 446, 21, BLACK)
    circle(409, 438, 7, WHITE)
    circle(579, 438, 7, WHITE)
    # raised worried eyebrows
    thick_line(336, 356, 428, 340, 9, STRIPE)
    thick_line(512, 340, 604, 356, 9, STRIPE)
    # nose + little "o" mouth
    poly([(448, 528), (492, 528), (470, 556)], PINK_DARK)
    thick_line(470, 556, 470, 578, 6, BLACK)
    ellipse(470, 596, 17, 13, BLACK)
    # whiskers
    thick_line(300, 540, 396, 556, 4, BLACK)
    thick_line(302, 570, 396, 570, 4, BLACK)
    thick_line(740, 540, 644, 556, 4, BLACK)
    thick_line(738, 570, 644, 570, 4, BLACK)


def draw_bubble():
    # white speech bubble with a tail pointing down at the cat
    poly([(748, 210), (814, 210), (742, 288)], BLACK)
    poly([(760, 208), (802, 208), (754, 272)], WHITE)
    rect(688, 52, 992, 214, WHITE)
    rect(688, 52, 992, 58, BLACK)
    rect(688, 208, 992, 214, BLACK)
    rect(688, 52, 694, 214, BLACK)
    rect(986, 52, 992, 214, BLACK)
    word = "MEOW?"
    text(word, 716, 108, 8, BLACK)


def draw_keyboard():
    rect(0, 700, 1024, 1024, KEY_DARK)
    rect(0, 700, 1024, 708, KEY_TOP)
    # top row of small keys
    labels = "QWERTYUIOP"
    x = 24
    for ch in labels:
        rect(x, 716, x + 76, 772, KEY_TOP)
        rect(x, 716, x + 76, 722, (90, 90, 110))
        text(ch, x + 26, 732, 3, (200, 200, 215))
        x += 88
    # second row, split around the giant Ctrl+Z key
    labels2 = "ASDF"
    x = 24
    for ch in labels2:
        rect(x, 788, x + 64, 844, KEY_TOP)
        text(ch, x + 22, 804, 3, (200, 200, 215))
        x += 76
    x = 728
    for ch in "JKL;":
        rect(x, 788, x + 64, 844, KEY_TOP)
        text(ch, x + 22, 804, 3, (200, 200, 215))
        x += 76
    # bottom row of small keys under the giant key
    x = 24
    for ch in "ZXCVBNM":
        rect(x, 1000, x + 60, 1024, KEY_TOP)
        x += 68
    # the giant yellow Ctrl+Z key -- the joke's punchline
    rect(320, 790, 704, 992, YELLOW)
    rect(320, 790, 704, 798, BLACK)
    rect(320, 984, 704, 992, BLACK)
    rect(320, 790, 328, 992, BLACK)
    rect(696, 790, 704, 992, BLACK)
    label = "CTRL+Z"
    text(label, 512 - text_width(label, 8) // 2, 872, 8, BLACK)


def draw_paw():
    # One paw still planted on the giant Ctrl+Z key. It sits high on the
    # key (centre y 806) so it reads as pressing the key without covering
    # the "CTRL+Z" label below it (label starts at y 872, paw ends ~862).
    # Three toe bumps on top + one pink pad + two separator strokes give
    # the paw a readable cat shape even at thumbnail size.
    ellipse(512, 806, 96, 56, ORANGE)
    ellipse(448, 764, 30, 22, ORANGE)
    ellipse(512, 752, 30, 22, ORANGE)
    ellipse(576, 764, 30, 22, ORANGE)
    ellipse(512, 812, 34, 18, PINK_DARK)
    thick_line(480, 762, 480, 792, 5, STRIPE)
    thick_line(544, 762, 544, 792, 5, STRIPE)


def draw():
    draw_background()
    draw_screen()
    draw_gibberish()
    draw_crossed_document()
    draw_undo_arrow()
    draw_cat()
    draw_bubble()
    draw_keyboard()
    draw_paw()


# -------------------------------------------------------------------- PNG
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    data = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload +
                struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        write_png(out)
    except OSError:
        # local clean-test fallback when /output is not writable
        write_png("entry.png")


if __name__ == "__main__":
    main()
