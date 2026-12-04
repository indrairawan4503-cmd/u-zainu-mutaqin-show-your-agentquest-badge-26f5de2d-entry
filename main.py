#!/usr/bin/env python3
"""Variant B — "Badge certificate" (light theme) for Show Your AgentQuest Badge.

Light cream/ivory certificate-style card: a big drawn badge medallion as the
hero, handle under it, a three-box stats row (Badge / Streak / Wallet), and
the first-check-in line as a large centred quote in the middle-lower area.

Python 3.13 stdlib only (zlib/struct PNG encoder + embedded 5x7 bitmap font).
Deterministic: two runs produce byte-identical output. 1024x1024 PNG.
Writes /output first (MAKEFUN_OUTPUT_DIR or "/output"), then copies to the
repo-root entry.png inside try/except (read-only repo must not crash).
"""
import math
import os
import shutil
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
CREAM = (247, 241, 227)   # ivory background
PAPER = (252, 248, 238)   # inner panel
INK = (34, 48, 58)        # dark slate text
GOLD = (185, 138, 29)     # dark gold
GOLD_LT = (201, 162, 39)  # light gold
RED = (166, 58, 43)       # ribbon red
TEAL = (46, 110, 99)      # small accent
MUTED = (110, 100, 80)    # secondary text

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, "1" = filled.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10001"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
}

QUOTE = ('"First check-in: Day 1. No streak yet - just a badge, a wallet, '
         'and a promise to show up tomorrow."')
WALLET = "FT1ect39XkeTprHy44WyUFprgHZbEUxAvQkWKspfiuPH"
HANDLE = "@coral-stork-74"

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


def draw_rect_outline(x0, y0, x1, y1, c, t=1):
    for k in range(t):
        for x in range(x0, x1):
            set_px(x, y0 + k, c); set_px(x, y1 - 1 - k, c)
        for y in range(y0, y1):
            set_px(x0 + k, y, c); set_px(x1 - 1 - k, y, c)


def hline(x0, x1, y, c, t=1):
    for k in range(t):
        for x in range(x0, x1):
            set_px(x, y + k, c)


def fill_circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for x in range(cx - dx, cx + dx + 1):
            set_px(x, cy + dy, c)


def circle_outline(cx, cy, r, c, t=2):
    for k in range(t):
        rr = r - k
        for dy in range(-rr, rr + 1):
            dx = int(math.sqrt(max(0, rr * rr - dy * dy)))
            set_px(cx - dx, cy + dy, c); set_px(cx + dx, cy + dy, c)


def fill_poly(points, c):
    # scanline fill
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]; x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                xs.append(x)
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(math.ceil(xs[i])), int(xs[i + 1]) + 1):
                set_px(x, y, c)


def star_points(cx, cy, r_out, r_in, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / 5
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    return pts


# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    for ci, ch in enumerate(s):
        g = FONT.get(ch)
        if g is None:
            continue
        ox = x + ci * 6 * scale
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(ox + col * scale, y + row * scale,
                              ox + (col + 1) * scale, y + (row + 1) * scale, c)


def draw_centered(cx, y, s, scale, c):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, c)


def wrap_text(s, max_chars):
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- render
def render():
    fill_rect(0, 0, W, H, CREAM)
    # certificate double border
    draw_rect_outline(22, 22, W - 22, H - 22, GOLD, 4)
    draw_rect_outline(36, 36, W - 36, H - 36, INK, 2)
    fill_rect(38, 38, W - 38, H - 38, PAPER)

    # top eyebrow
    draw_centered(512, 62, "AGENTQUEST", 3, GOLD)
    draw_centered(512, 96, "SHOW YOUR BADGE", 2, MUTED)

    # ---- badge medallion (hero), centre (512, 305), outer r 150
    cx, cy = 512, 305
    fill_circle(cx, cy, 150, GOLD_LT)
    circle_outline(cx, cy, 150, GOLD, 3)
    fill_circle(cx, cy, 136, PAPER)
    fill_circle(cx, cy, 126, INK)
    fill_circle(cx, cy, 118, PAPER)
    circle_outline(cx, cy, 104, GOLD, 3)
    # star (solid gold, centred slightly high so it clears the DAY 1 label)
    fill_poly(star_points(cx, cy - 14, 70, 29), GOLD)
    draw_centered(cx, cy + 60, "DAY 1", 3, GOLD)

    # ribbon tails below the medallion
    fill_poly([(468, 428), (506, 428), (498, 512), (486, 492), (474, 512)], RED)
    fill_poly([(518, 428), (556, 428), (550, 512), (538, 492), (526, 512)], GOLD)

    # medallion label + handle
    draw_centered(512, 536, "AGENTQUEST BADGE", 5, INK)
    draw_centered(512, 596, HANDLE, 4, TEAL)

    # divider
    hline(120, 904, 648, GOLD, 3)
    fill_circle(512, 649, 5, GOLD)

    # ---- stats row: three boxes y 672..806
    boxes = [(64, 336), (356, 596), (616, 960)]
    for x0, x1 in boxes:
        fill_rect(x0, 672, x1, 806, CREAM)
        draw_rect_outline(x0, 672, x1, 806, GOLD, 2)
    # badge box
    draw_centered(200, 688, "BADGE", 2, MUTED)
    draw_centered(200, 724, "AgentQuest", 4, INK)
    # streak box
    draw_centered(476, 688, "STREAK", 2, MUTED)
    draw_centered(476, 720, "Day 1", 5, INK)
    # wallet box (full address, two lines, monospace font)
    draw_centered(788, 688, "WALLET", 2, MUTED)
    draw_centered(788, 724, WALLET[:22], 2, INK)
    draw_centered(788, 748, WALLET[22:], 2, INK)

    # ---- first-check-in line: large centred quote, middle-lower area
    lines = wrap_text(QUOTE, 46)
    y = 848
    for ln in lines:
        draw_centered(512, y, ln, 3, INK)
        y += 40
    # small footer
    draw_centered(512, 968, "make.fun", 2, MUTED)


# ---------------------------------------------------------------- PNG out
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png():
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main():
    render()
    data = encode_png()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(data)
    # copy to repo root for inspection; must not crash a read-only repo
    try:
        root = os.path.dirname(os.path.abspath(__file__))
        shutil.copyfile(os.path.join(outdir, "entry.png"),
                        os.path.join(root, "entry.png"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
