#!/usr/bin/env python3
"""The Daily World - Saturday 5 December 2026.

Draws a one-page newspaper front page summing up the world news of
Saturday 5 December 2026 and writes it to /output/entry.png.

Pure standard library only. Deterministic: no clock, no randomness,
no network. Every run writes byte-identical output.

Stories (all first reported 5 December 2026):
  - Kyiv: Russian strikes kill 25, German embassy damaged.
  - India: RBI raises the repo rate 50bp to 6%.
  - Sarov: blast at Russia's nuclear research centre kills 5.
  - Gaza: winter rains flood displacement camps.
  - Markets: Bitcoin falls below $50,000.
  - Chess: Gukesh-Sindarov Game 9 ends in a draw.
  - In brief: Bolton sentenced to 6 months; UN seeks $2.8bn for the
    Horn of Africa; four cheetah cubs born at Kuno (India total 66);
    Gagan Narang elected IOA president; Kim Jong Un ends China visit;
    World Soil Day.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# Palette: classic newsprint.
PAPER = (246, 241, 229)
INK = (20, 20, 20)
RED = (163, 22, 33)
BLUE = (29, 53, 87)
GREY = (107, 107, 96)
LIGHT = (226, 219, 200)
GOLD = (176, 132, 52)

# ---------------------------------------------------------------- font
# Hand-drawn 5x7 bitmap font. Each glyph is 7 rows of 5 cells,
# '#' = ink, '.' = blank. Uppercase, digits and punctuation only.

FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", "..#..", "..#.."),
    ',': (".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."),
    ':': (".....", "..#..", ".....", ".....", "..#..", ".....", "....."),
    ';': (".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", "#...#", ".###.", "#####", ".###.", "#...#", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
}

CHAR_W = 6  # 5 glyph columns + 1 column of spacing


def text_width(s, scale):
    return len(s) * CHAR_W * scale


def wrap_text(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in s.split(" "):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word) if cur else word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            for xx in range(x, x + w):
                if 0 <= xx < self.w:
                    i = (yy * self.w + xx) * 3
                    self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - half, yy, 2 * half + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t < d <= r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, int(xs[j + 1]) - int(xs[j]) + 1, 1, c)

    def text(self, s, x, y, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT['?'])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += CHAR_W * scale
        return cx - x

    def text_center(self, s, cx, y, scale, c):
        w = text_width(s, scale)
        return self.text(s, cx - w // 2, y, scale, c)

    def block(self, s, x, y, scale, max_w, c, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        max_chars = max(1, max_w // (CHAR_W * scale))
        lh = leading if leading is not None else 9 * scale
        for line in wrap_text(s, max_chars):
            self.text(line, x, y, scale, c)
            y += lh
        return y


# ---------------------------------------------------------------- PNG

def png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", ihdr)
    png += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------- illustrations

def kyiv_skyline(cv, x0, y0, x1, y1):
    """City towers with smoke: the Kyiv strike. Fills a tall box."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, LIGHT)
    base = y1 - 4
    h = y1 - y0
    # towers spread across the full box width
    w = x1 - x0
    step = (w - 24) // 5
    fracs = [0.55, 0.72, 0.45, 0.62, 0.35]
    tops = []
    for i, fr in enumerate(fracs):
        tx = x0 + 12 + i * step
        tw = step - 10
        th = int(h * fr)
        cv.rect(tx, base - th, tw, th, INK)
        for wy in range(base - th + 10, base - 8, 22):
            for wx in range(tx + 6, tx + tw - 8, 14):
                cv.rect(wx, wy, 6, 8, LIGHT)
        tops.append((tx, tw, th))
    # smoke rising from the tallest tower (index 1)
    tx, tw, th = tops[1]
    scx = tx + tw // 2
    cv.circle(scx, y0 + 22, 14, GREY)
    cv.circle(scx - 12, y0 + 10, 10, GREY)
    cv.circle(scx + 12, y0 + 8, 9, GREY)
    # flame on the tallest tower
    cv.poly([(scx - 10, base - th), (scx, base - th - 22),
             (scx + 10, base - th)], RED)


def rate_chart(cv, x0, y0, x1, y1):
    """Rising bars and an upward arrow: the RBI rate hike to 6%.
    Drawn to fit a short strip (about 46 px tall)."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, LIGHT)
    base = y1 - 3
    # rising bars
    bx = x0 + 24
    heights = [10, 14, 12, 18, 16, 22, 20, 26]
    for h in heights:
        cv.rect(bx, base - h, 30, h, GOLD)
        bx += 44
    # red arrow line climbing to the top right
    pts = [(x0 + 24, base - 16), (x0 + 112, base - 20),
           (x0 + 200, base - 18), (x0 + 288, base - 24),
           (x0 + 376, base - 22), (x0 + 440, base - 30)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    hx, hy = pts[-1]
    cv.poly([(hx, hy), (hx - 12, hy - 2), (hx - 2, hy + 10)], RED)


def sarov(cv, x0, y0, x1, y1):
    """Research facility with a blast flame and smoke: Sarov.
    Drawn to fit a short strip (about 46 px tall)."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, LIGHT)
    base = y1 - 3
    # low facility blocks
    cv.rect(x0 + 16, base - 18, 90, 18, INK)
    cv.rect(x0 + 118, base - 28, 70, 28, INK)
    cv.rect(x0 + 200, base - 14, 96, 14, INK)
    cv.rect(x0 + 308, base - 22, 64, 22, INK)
    # small dome on the middle block
    cx = x0 + 153
    for dy in range(0, 9):
        half = int((9 * 9 - dy * dy) ** 0.5)
        cv.rect(cx - half, base - 28 - 9 + dy, 2 * half + 1, 1, INK)
    # windows
    for wx in (x0 + 26, x0 + 210, x0 + 318):
        cv.rect(wx, base - 12, 8, 6, LIGHT)
    # small flame over the dome
    cv.poly([(cx - 6, base - 36), (cx, base - 44), (cx + 6, base - 36)],
            RED)
    # smoke, top right
    cv.circle(x0 + 330, y0 + 12, 6, GREY)
    cv.circle(x0 + 342, y0 + 6, 5, GREY)
    cv.circle(x0 + 318, y0 + 6, 4, GREY)


def rain(cv, x0, y0, x1, y1):
    """Rain clouds over tents: the flooded Gaza camps.
    Drawn to fit a short strip (about 46 px tall)."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, LIGHT)
    # two small dark clouds
    for ccx, ccy in ((x0 + 70, y0 + 9), (x0 + 200, y0 + 7)):
        cv.circle(ccx, ccy, 8, BLUE)
        cv.circle(ccx - 9, ccy + 3, 6, BLUE)
        cv.circle(ccx + 9, ccy + 3, 6, BLUE)
        cv.rect(ccx - 15, ccy, 30, 6, BLUE)
    # short diagonal rain streaks
    for rx in range(x0 + 12, x1 - 8, 26):
        cv.line(rx, y0 + 22, rx - 6, y0 + 30, BLUE, 2)
    # tents below
    base = y1 - 3
    for tx in (x0 + 20, x0 + 120, x0 + 220):
        cv.poly([(tx, base), (tx + 34, base - 13), (tx + 68, base)], INK)
        cv.poly([(tx + 28, base), (tx + 34, base - 7), (tx + 40, base)],
                PAPER)


def btc_down(cv, x0, y0, x1, y1):
    """Falling bars and a downward arrow: Bitcoin under $50,000.
    Drawn to fit a short strip (about 46 px tall)."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, LIGHT)
    base = y1 - 3
    # falling bars
    bx = x0 + 24
    heights = [26, 22, 24, 18, 20, 14, 16, 10]
    for h in heights:
        cv.rect(bx, base - h, 30, h, BLUE)
        bx += 44
    # red arrow line falling to the bottom right
    pts = [(x0 + 24, base - 32), (x0 + 112, base - 28),
           (x0 + 200, base - 30), (x0 + 288, base - 24),
           (x0 + 376, base - 26), (x0 + 440, base - 18)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    hx, hy = pts[-1]
    cv.poly([(hx, hy), (hx - 12, hy + 2), (hx - 2, hy - 10)], RED)


def chessboard(cv, x0, y0, x1, y1):
    """A chessboard band with two kings facing off: Gukesh-Sindarov.
    Drawn to fit a short strip (about 46 px tall)."""
    cv.rect(x0, y0, x1 - x0, y1 - y0, LIGHT)
    sq = 22
    bw, bh = 8 * sq, 2 * sq
    bx = x0 + (x1 - x0 - bw) // 2
    by = y0 + (y1 - y0 - bh) // 2
    for r in range(2):
        for c in range(8):
            if (r + c) % 2 == 0:
                cv.rect(bx + c * sq, by + r * sq, sq, sq, INK)
    # white king (left) and red king (right) as discs on the board
    kx, ky = bx + sq, by + bh // 2
    cv.circle(kx, ky, 8, PAPER)
    cv.ring(kx, ky, 8, INK, 2)
    kx2, ky2 = bx + 6 * sq + sq // 2, by + bh // 2
    cv.circle(kx2, ky2, 8, RED)
    cv.ring(kx2, ky2, 8, INK, 2)


# ------------------------------------------------------- layout helpers

def kicker(cv, s, x, y):
    cv.text(s, x, y, 2, RED)


def headline(cv, lines, x, y, scale=3):
    for ln in lines:
        cv.text(ln, x, y, scale, INK)
        y += 9 * scale
    return y


def rule(cv, y, x0=28, x1=996, t=2, c=INK):
    cv.hline(x0, y, x1 - x0, c, t)


def column(cv, x, w, kick, head_lines, body, illo, y_top, y_bot):
    kicker(cv, kick, x, y_top)
    y = headline(cv, head_lines, x, y_top + 24)
    y = cv.block(body, x, y + 8, 2, w, INK, leading=16)
    illo_y0 = y_bot - 46
    if y <= illo_y0:
        illo(cv, x, illo_y0, x + w, y_bot)
    return y


# ------------------------------------------------------- page

def build():
    cv = Canvas(W, H, PAPER)
    # double outer border
    cv.hline(8, 8, 1008, INK, 3)
    cv.hline(8, 1013, 1008, INK, 3)
    cv.vline(8, 8, 1008, INK, 3)
    cv.vline(1013, 8, 1008, INK, 3)
    cv.hline(16, 16, 992, INK, 1)
    cv.hline(16, 1007, 992, INK, 1)
    cv.vline(16, 16, 992, INK, 1)
    cv.vline(1007, 16, 992, INK, 1)

    # ---- nameplate
    cv.text_center("THE DAILY WORLD", 512, 34, 7, INK)
    cv.hline(28, 92, 968, RED, 3)
    cv.hline(28, 97, 968, INK, 1)
    cv.text("SATURDAY 5 DECEMBER 2026", 28, 106, 2, RED)
    right = "ONE DAY, ONE PAGE, THE WORLD"
    cv.text(right, 996 - text_width(right, 2), 106, 2, INK)
    rule(cv, 130)

    # ---- lead story: Kyiv
    kicker(cv, "WAR IN UKRAINE", 28, 152)
    y = headline(cv, ["KYIV HIT:", "25 DEAD"], 28, 176, scale=6)
    cv.block("RUSSIAN STRIKES ON KYIV KILLED 25 PEOPLE AND DAMAGED "
             "THE GERMAN EMBASSY.", 28, 272, 2, 440, INK, leading=18)
    cv.block("GERMANY SUMMONED THE RUSSIAN AMBASSADOR IN PROTEST.",
             28, 332, 2, 440, INK, leading=18)
    kyiv_skyline(cv, 488, 148, 996, 388)

    rule(cv, 400)

    # ---- row 2: RBI / Sarov
    column(cv, 28, 472, "ECONOMY - INDIA",
           ["RBI LIFTS RATE", "TO 6 PERCENT"],
           "INDIA'S CENTRAL BANK RAISED ITS KEY REPO RATE BY 50 "
           "BASIS POINTS TO 6 PERCENT, CITING INFLATION.",
           rate_chart, 412, 608)
    cv.vline(512, 412, 196, INK, 1)
    column(cv, 524, 472, "RUSSIA",
           ["BLAST AT SAROV", "KILLS FIVE"],
           "FIVE PEOPLE DIED IN A BLAST AT RUSSIA'S SAROV NUCLEAR "
           "RESEARCH CENTRE. OFFICIALS SAID THERE WAS NO RADIATION "
           "RISK.",
           sarov, 412, 608)

    rule(cv, 620)

    # ---- row 3: Gaza / Bitcoin / Chess
    column(cv, 28, 310, "GAZA",
           ["RAINS FLOOD", "GAZA CAMPS"],
           "HEAVY WINTER RAINS FLOODED CAMPS IN GAZA, WORSENING "
           "CONDITIONS FOR FAMILIES.",
           rain, 632, 832)
    cv.vline(345, 632, 200, INK, 1)
    column(cv, 352, 310, "MARKETS",
           ["BITCOIN UNDER", "$50,000"],
           "BITCOIN FELL BELOW $50,000 AS WORRIES OVER ENCRYPTION "
           "SECURITY SHOOK CRYPTO MARKETS.",
           btc_down, 632, 832)
    cv.vline(669, 632, 200, INK, 1)
    column(cv, 676, 320, "CHESS",
           ["GAME 9 ENDS", "IN A DRAW"],
           "GUKESH AND SINDAROV DREW GAME 9 OF THE WORLD CHESS "
           "CHAMPIONSHIP. SINDAROV KEEPS A TWO-POINT LEAD.",
           chessboard, 632, 832)

    rule(cv, 844)

    # ---- row 4: UN aid + in brief
    kicker(cv, "AID", 28, 858)
    y = headline(cv, ["UN SEEKS $2.8BN FOR HORN"], 28, 884, scale=3)
    cv.block("THE UNITED NATIONS APPEALED FOR $2.8 BILLION TO FIGHT "
             "HUNGER AND FAMINE RISK IN THE HORN OF AFRICA.",
             28, 916, 2, 612, INK, leading=16)
    cv.vline(656, 856, 112, INK, 1)
    kicker(cv, "IN BRIEF", 672, 858)
    briefs = [
        "BOLTON JAILED 6 MONTHS.",
        "4 CUBS AT KUNO. TOTAL 66.",
        "NARANG IS IOA PRESIDENT.",
        "KIM ENDS CHINA VISIT.",
    ]
    by = 876
    for b in briefs:
        by = cv.block("- " + b, 672, by, 2, 324, INK, leading=16)

    rule(cv, 972, t=1)
    cv.text_center(
        "THE DAILY WORLD - SATURDAY 5 DECEMBER 2026 - WORLD SOIL DAY",
        512, 982, 1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
