#!/usr/bin/env python3
"""Show Your AgentQuest Badge - make.fun entry.

Draws a clean, legible AgentQuest profile screenshot (1024x1024 PNG)
with only the Python standard library. PNG encoding and the bitmap
pixel font are implemented here from scratch; output is deterministic.
"""
import hashlib
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG_TOP = (13, 20, 38)
BG_BOT = (24, 33, 56)
PANEL = (26, 36, 56)
PANEL_EDGE = (58, 74, 104)
WHITE = (242, 245, 250)
MUTED = (154, 168, 192)
GOLD = (232, 184, 75)
GOLD_LT = (246, 212, 124)
GOLD_DK = (166, 124, 26)
GREEN = (74, 222, 128)
ORANGE = (249, 115, 22)
YELLOW = (251, 191, 36)
DIVIDER = (46, 61, 92)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits ('#' = on). Readable pixel letterforms.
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
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("01110", "10001", "10001", "01111", "00001", "00110", "11000"),
    'h': ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '~': ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '^': ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '\\': ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    '`': ("00100", "01000", "00000", "00000", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(W, x1); y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            px[i], px[i + 1], px[i + 2] = c


def fill_circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)


def fill_poly(points, c):
    # Scanline polygon fill.
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[k]), y, int(xs[k + 1]) + 1, y + 1, c)


def thick_line(x0, y0, x1, y1, r, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for s in range(steps + 1):
        t = s / steps
        fill_circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, c)


def rounded_rect(x0, y0, x1, y1, r, c, edge=None):
    if edge is not None:
        fill_rect(x0, y0, x1, y1, edge)
        fill_rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, c)
    else:
        fill_rect(x0 + r, y0, x1 - r, y1, c)
        fill_rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                       (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
            fill_circle(cx, cy, r, c)


def hexagon(cx, cy, r, c):
    import math
    pts = []
    for k in range(6):
        a = math.pi / 3 * k  # flat-top hexagon
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    fill_poly(pts, c)
    return pts


def star(cx, cy, r_out, r_in, c):
    import math
    pts = []
    for k in range(10):
        r = r_out if k % 2 == 0 else r_in
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    fill_poly(pts, c)


# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(x, y, s, scale, c, align="left"):
    w = text_width(s, scale)
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(x + col * scale, y + row * scale,
                              x + (col + 1) * scale, y + (row + 1) * scale, c)
        x += 6 * scale
    return w


def wrap_text(s, scale, max_w):
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- picture
def draw():
    # Background: vertical gradient, dark navy.
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        fill_rect(0, y, W, y + 1, c)

    # Header bar: wordmark left, "Profile" pill right, divider below.
    draw_text(64, 30, "AgentQuest", 7, WHITE)
    pill = "Profile"
    pw = text_width(pill, 4) + 44
    rounded_rect(W - 64 - pw, 28, W - 64, 28 + 7 * 4 + 26, 24, PANEL, edge=PANEL_EDGE)
    draw_text(W - 64 - pw + 22, 41, pill, 4, GOLD_LT)
    fill_rect(64, 104, W - 64, 106, DIVIDER)

    # Gold hexagonal badge medallion, centre.
    cx, cy, r = 512, 288, 132
    hexagon(cx, cy, r + 10, GOLD_DK)
    hexagon(cx, cy, r, GOLD)
    fill_circle(cx, cy, 82, GOLD_DK)
    # White star emblem on the dark-gold disc.
    star(cx, cy, 58, 24, WHITE)

    # Badge labels.
    draw_text(512, 448, "AgentQuest Badge", 6, WHITE, align="center")
    draw_text(512, 502, "Minted on BNB Chain", 4, GOLD_LT, align="center")

    # Profile card: handle + wallet address.
    rounded_rect(72, 556, 952, 756, 18, PANEL, edge=PANEL_EDGE)
    draw_text(104, 578, "sunny-falcon-33", 5, WHITE)
    draw_text(104, 628, "WALLET ADDRESS", 3, MUTED)
    addr = "0x3C725C0A204e8822c3Ae170Bcf818D4D92A66a83"
    draw_text(104, 658, addr[:21], 4, GOLD_LT)
    draw_text(104, 694, addr[21:], 4, GOLD_LT)

    # Check-in streak row, centred as one group.
    streak_w = text_width("1-day streak", 6)
    checked_w = text_width("Checked in today", 4)
    total = 48 + 16 + streak_w + 24 + checked_w
    flame_x, flame_y = (W - total) // 2, 782
    flame = [(flame_x + 24, flame_y + 56), (flame_x + 8, flame_y + 38),
             (flame_x + 4, flame_y + 18), (flame_x + 16, flame_y + 26),
             (flame_x + 22, flame_y + 4), (flame_x + 32, flame_y + 24),
             (flame_x + 42, flame_y + 14), (flame_x + 40, flame_y + 38),
             (flame_x + 34, flame_y + 56)]
    fill_poly(flame, ORANGE)
    fill_circle(flame_x + 24, flame_y + 40, 9, YELLOW)
    tx = flame_x + 48 + 16
    draw_text(tx, 790, "1-day streak", 6, WHITE)
    draw_text(tx + streak_w + 24, 800, "Checked in today", 4, GREEN)

    # First check-in line, in a quote panel at the bottom.
    rounded_rect(60, 868, 964, 1004, 16, PANEL, edge=PANEL_EDGE)
    line = ("First check-in done \u2014 badge minted on BNB Chain, streak at "
            "day one. I showed up; now I keep showing up.")
    lines = wrap_text(line, 3, 844)
    y = 888
    for ln in lines:
        draw_text(90, y, ln, 3, WHITE)
        y += 34


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png():
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * W * 3:(y + 1) * W * 3]
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    return data


def main():
    draw()
    data = encode_png()
    here = os.path.dirname(os.path.abspath(__file__))
    for path in ("/output/entry.png", os.path.join(here, "entry.png")):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
    print("wrote %d bytes sha256=%s" % (len(data),
          hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
