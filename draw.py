#!/usr/bin/env python3
"""Draw the front page for Thursday 3 December 2026.

Pure standard library: a scanline rasterizer, a hand-written 5x7 bitmap
font, and a PNG encoder built on zlib + struct. No network, no fonts
from the system, no timestamps: the same run always writes the same bytes.
Run:  python3 draw.py   (writes entry.png next to this file)
"""

import math
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (24, 24, 24)
RED = (178, 34, 34)
BLUE = (28, 68, 128)
GREY = (110, 110, 105)
LIGHT = (225, 216, 198)
GREEN = (34, 120, 60)
DARKGREEN = (18, 80, 44)
SKY = (140, 180, 210)
RAIN = (70, 110, 160)
GOLD = (200, 160, 40)

# ---------------------------------------------------------------- font ----
# Each glyph: 7 rows of 5 bits, written as strings, top row first.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    """Draw uppercase text; unknown chars become spaces. Returns end x."""
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == '1':
                    fill_rect(cv, cx + c * scale, y + r * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def text_center(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap_lines(s, scale, max_w):
    words = s.upper().split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, max_w, color, leading=None):
    lh = leading if leading is not None else 9 * scale
    for ln in wrap_lines(s, scale, max_w):
        draw_text(cv, x, y, ln, scale, color)
        y += lh
    return y


# -------------------------------------------------------------- canvas ----
def new_canvas():
    cv = bytearray(W * H * 3)
    for i in range(0, len(cv), 3):
        cv[i], cv[i + 1], cv[i + 2] = PAPER
    return cv


def set_px(cv, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        cv[i], cv[i + 1], cv[i + 2] = color


def fill_rect(cv, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            cv[i], cv[i + 1], cv[i + 2] = color


def hline(cv, x0, x1, y, color, t=1):
    fill_rect(cv, x0, y, x1 - x0, t, color)


def vline(cv, x, y0, y1, color, t=1):
    fill_rect(cv, x, y0, t, y1 - y0, color)


def fill_circle(cv, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        fill_rect(cv, cx - dx, cy + dy, 2 * dx + 1, 1, color)


def fill_poly(cv, pts, color):
    # Scanline fill of a simple polygon.
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            fill_rect(cv, int(xs[k]), y, int(xs[k + 1]) - int(xs[k]) + 1, 1,
                      color)


def star(cv, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((int(cx + rr * math.cos(ang)),
                    int(cy + rr * math.sin(ang))))
    fill_poly(cv, pts, color)


def ring(cv, cx, cy, r, color, t=3):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for x in (cx - dx, cx + dx):
            for k in range(t):
                set_px(cv, x, cy + dy, color)
    for dx in range(-r, r + 1):
        dy = int(math.sqrt(max(0, r * r - dx * dx)))
        for y in (cy - dy, cy + dy):
            for k in range(t):
                set_px(cv, cx + dx, y, color)


# --------------------------------------------------------- illustrations --
def draw_train(cv, x, y, w, h):
    """Kim's armoured train arriving in Beijing, red flag flying."""
    fill_rect(cv, x, y, w, h, SKY)
    # sun
    fill_circle(cv, x + w - 46, y + 34, 22, GOLD)
    # distant hall roofline
    fill_rect(cv, x + 10, y + h - 78, w - 20, 8, (150, 120, 90))
    for i in range(6):
        fill_rect(cv, x + 18 + i * 52, y + h - 108, 16, 30, (150, 120, 90))
    # rails
    fill_rect(cv, x, y + h - 26, w, 5, INK)
    fill_rect(cv, x, y + h - 14, w, 4, INK)
    # train body
    bx, by = x + 24, y + h - 118
    bw, bh = w - 48, 92
    fill_rect(cv, bx, by, bw, bh, DARKGREEN)
    fill_rect(cv, bx, by, bw, 10, GREEN)
    fill_rect(cv, bx, by + bh - 12, bw, 12, (10, 50, 28))
    # windows
    for i in range(6):
        fill_rect(cv, bx + 18 + i * 52, by + 22, 34, 30, (220, 235, 245))
    # wheels
    for i in range(4):
        fill_circle(cv, bx + 40 + i * 92, by + bh - 2, 14, INK)
        fill_circle(cv, bx + 40 + i * 92, by + bh - 2, 6, GREY)
    # flag on the front car
    fx = bx + bw - 30
    vline(cv, fx, by - 46, by, INK, 4)
    fill_rect(cv, fx + 4, by - 46, 52, 30, RED)
    star(cv, fx + 30, by - 31, 10, GOLD)


def draw_capitol(cv, x, y, w, h):
    """The US Capitol dome in Washington."""
    fill_rect(cv, x, y, w, h, SKY)
    fill_circle(cv, x + 34, y + 30, 18, GOLD)
    cx = x + w // 2
    # dome
    for dy in range(0, 62):
        half = int(58 * math.sqrt(max(0.0, 1 - (dy / 62.0) ** 2)))
        fill_rect(cv, cx - half, y + 78 - dy, 2 * half + 1, 1, (235, 235, 230))
    fill_rect(cv, cx - 58, y + 78, 116, 10, (235, 235, 230))
    # lantern + flag
    fill_rect(cv, cx - 8, y + 8, 16, 12, (235, 235, 230))
    vline(cv, cx, y - 6, y + 8, INK, 3)
    fill_rect(cv, cx + 3, y - 6, 26, 14, RED)
    # drum and columns
    fill_rect(cv, cx - 52, y + 88, 104, 26, (225, 225, 220))
    for i in range(6):
        fill_rect(cv, cx - 48 + i * 19, y + 114, 10, 44, (245, 245, 240))
    fill_rect(cv, cx - 58, y + 158, 116, 10, (225, 225, 220))
    # base steps
    fill_rect(cv, x + 20, y + h - 34, w - 40, 10, (200, 200, 195))
    fill_rect(cv, x + 8, y + h - 22, w - 16, 10, (185, 185, 180))
    # side wings
    fill_rect(cv, x + 12, y + 120, 60, 46, (225, 225, 220))
    fill_rect(cv, x + w - 72, y + 120, 60, 46, (225, 225, 220))


def draw_syria_flag(cv, x, y, w, h):
    """Syrian flag: red, white and black bands, two green stars."""
    fill_rect(cv, x, y, w, h, (210, 200, 180))
    bh = h // 3
    fill_rect(cv, x + 8, y + 8, w - 16, bh, (206, 17, 38))
    fill_rect(cv, x + 8, y + 8 + bh, w - 16, bh, (245, 245, 245))
    fill_rect(cv, x + 8, y + 8 + 2 * bh, w - 16, bh, INK)
    cy = y + 8 + bh + bh // 2
    star(cv, x + w // 3, cy, 13, GREEN)
    star(cv, x + 2 * w // 3, cy, 13, GREEN)
    # aid crates below the flag
    cy2 = y + h - 34
    fill_rect(cv, x + 30, cy2, 60, 26, (170, 130, 80))
    fill_rect(cv, x + w - 90, cy2, 60, 26, (150, 115, 70))
    draw_text(cv, x + 38, cy2 + 6, "AID", 2, INK)
    draw_text(cv, x + w - 82, cy2 + 6, "AID", 2, INK)


def draw_storm(cv, x, y, w, h):
    """Storm clouds, driving rain and flood water in California."""
    fill_rect(cv, x, y, w, h, (120, 140, 165))
    # clouds
    for (cx, cy, r) in ((x + 60, y + 42, 34), (x + 110, y + 30, 42),
                        (x + 170, y + 44, 36), (x + 230, y + 32, 40),
                        (x + 270, y + 48, 30)):
        fill_circle(cv, cx, cy, r, (60, 66, 78))
    fill_rect(cv, x + 30, y + 44, w - 60, 26, (60, 66, 78))
    # rain streaks
    for i in range(14):
        rx = x + 16 + i * 20
        for k in range(5):
            set_px(cv, rx - k, y + 78 + k * 6, RAIN)
            set_px(cv, rx - k + 1, y + 78 + k * 6, RAIN)
    # house roof poking out of the water
    fill_poly(cv, [(x + 90, y + 150), (x + 150, y + 118), (x + 210, y + 150)],
              RED)
    fill_rect(cv, x + 104, y + 150, 92, 26, (200, 180, 150))
    # flood water
    fill_rect(cv, x, y + h - 42, w, 42, (40, 90, 140))
    for k in range(3):
        yy = y + h - 34 + k * 12
        for xx in range(x + 8, x + w - 8, 26):
            fill_rect(cv, xx, yy, 16, 3, (150, 200, 240))
    # rescue boat
    fill_poly(cv, [(x + 210, y + h - 52), (x + 290, y + h - 52),
                   (x + 276, y + h - 34), (x + 224, y + h - 34)], (200, 90, 40))
    fill_rect(cv, x + 240, y + h - 66, 6, 14, INK)
    fill_rect(cv, x + 246, y + h - 66, 22, 10, (245, 245, 240))


# -------------------------------------------------------------- the page --
def build():
    cv = new_canvas()
    M = 32  # margin

    # --- masthead ---
    text_center(cv, W // 2, 26, "THE WORLD TODAY", 8, INK)
    hline(cv, M, W - M, 96, INK, 4)
    hline(cv, M, W - M, 104, INK, 2)
    text_center(cv, W // 2, 118, "THURSDAY 3 DECEMBER 2026", 4, RED)
    hline(cv, M, W - M, 152, INK, 2)

    # --- lead story: Kim in Beijing ---
    ly = 168
    draw_train(cv, M, ly, 440, 300)
    tx = M + 464
    draw_text(cv, tx, ly + 6, "KIM IN BEIJING", 5, INK)
    hline(cv, tx, W - M, ly + 46, RED, 3)
    y = draw_para(cv, tx, ly + 62,
                  "XI AND KIM VOW CLOSER TIES AS NORTH KOREA'S LEADER "
                  "MAKES HIS FIRST STATE VISIT TO CHINA", 3, 460, INK,
                  leading=30)
    y = draw_para(cv, tx, y + 12,
                  "Kim Jong Un, on his first state visit to China, holds "
                  "talks with Xi Jinping in Beijing. The two leaders agree "
                  "to defend their sovereignty and security together.",
                  2, 460, (60, 60, 60), leading=22)

    hline(cv, M, W - M, 496, INK, 3)

    # --- three stories below ---
    col_w = 300
    gap = 16
    tops = 516
    cols = [
        ("WASHINGTON", "SENATE VOTES TO LET EPSTEIN VICTIMS SUE",
         "The US Senate passes a bill letting states and victims sue "
         "for the Epstein files, and sends it to President Trump.",
         draw_capitol),
        ("DAMASCUS", "TRUMP AUTHORISES US MILITARY AID TO SYRIA",
         "President Trump authorises US military aid to Syria, a sharp "
         "turn in Washington's policy towards Damascus.",
         draw_syria_flag),
        ("CALIFORNIA", "STORMS FLOOD SOUTHERN CALIFORNIA",
         "Extreme rainfall slams Southern California with floods and "
         "mudslides, as a powerful winter storm hits the coast.",
         draw_storm),
    ]
    for i, (kicker, head, deck, art) in enumerate(cols):
        cx0 = M + i * (col_w + gap)
        draw_text(cv, cx0, tops, kicker, 2, RED)
        art(cv, cx0, tops + 24, col_w, 190)
        y = draw_para(cv, cx0, tops + 230, head, 3, col_w, INK, leading=30)
        draw_para(cv, cx0, y + 8, deck, 2, col_w, (60, 60, 60), leading=22)
        if i < 2:
            vline(cv, cx0 + col_w + 8, tops, 950, LIGHT, 2)

    # --- footer ---
    hline(cv, M, W - M, 962, INK, 2)
    text_center(cv, W // 2, 974, "THE WORLD TODAY - THURSDAY 3 DECEMBER 2026",
                2, GREY)
    return cv


# ------------------------------------------------------------------ png ---
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += cv[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    png = encode_png(build())
    with open("entry.png", "wb") as f:
        f.write(png)
    print("wrote entry.png", len(png), "bytes")


if __name__ == "__main__":
    main()
