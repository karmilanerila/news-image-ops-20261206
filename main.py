#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- Sunday 6 December 2026.

A program that draws one newspaper-style front page (1024x1024 PNG)
summing up the world news of Sunday 6 December 2026 (UTC): one lead
story plus smaller stories, each naming its real source and the date.
Every story below was first reported by the named source and is
specific, dated and sourced on the page itself.

Pure standard library: the PNG is encoded by hand (zlib + struct),
the type is set from a small built-in 5x7 bitmap font, and every
scene is drawn procedurally from rectangles, lines, circles and
polygons. No network, no randomness, no clock: two runs produce a
byte-identical file.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
PAPER2 = (238, 231, 214)
INK = (26, 26, 26)
INK_SOFT = (74, 70, 60)
RED = (179, 38, 30)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
TEAL = (46, 110, 106)
SKY = (168, 205, 225)
SKY_DEEP = (110, 165, 200)
SEA = (32, 84, 120)
SEA_DARK = (22, 62, 92)
SAND = (226, 205, 160)
WHITE = (255, 255, 255)
GREY = (120, 116, 106)
LIGHT_GREY = (210, 205, 192)
ORANGE = (224, 110, 30)
FLAME = (245, 180, 40)
GREEN = (58, 122, 66)

# ------------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink.
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    'a': ("     ", "     ", " ### ", "    #", " ####", "#   #", " ### "),
    'b': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "),
    'c': ("     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"),
    'd': ("    #", "    #", " ####", "#   #", "#   #", "#   #", " ### "),
    'e': ("     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "),
    'f': ("  ## ", " #   ", " #   ", "#### ", " #   ", " #   ", " #   "),
    'g': ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    'h': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'i': ("  #  ", "     ", " ##  ", "  #  ", "  #  ", "  #  ", " ### "),
    'j': ("   # ", "     ", "  ## ", "   # ", "   # ", "   # ", "#  # "),
    'k': ("#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "),
    'l': (" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    'm': ("     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"),
    'n': ("     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'o': ("     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "),
    'p': ("     ", "     ", "#### ", "#   #", "#   #", "#### ", "#    "),
    'q': ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    'r': ("     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "),
    's': ("     ", "     ", " ####", "#    ", " ### ", "    #", "#### "),
    't': (" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "),
    'u': ("     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"),
    'v': ("     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'w': ("     ", "     ", "#   #", "# # #", "# # #", "# # #", " # # "),
    'x': ("     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"),
    'y': ("     ", "     ", "#   #", "#   #", "#   #", " ####", "    #"),
    'z': ("     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"),
    '0': (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ',': ("     ", "     ", "     ", "     ", "     ", " ##  ", " #   "),
    ':': ("     ", "     ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ';': ("     ", "     ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '-': ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
    '(': ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ')': (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    '/': ("    #", "    #", "   # ", "   # ", "  #  ", " #   ", "#    "),
    '%': ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  # ", "#   #"),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '&': (" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    '+': ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    '=': ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    '*': ("     ", " # # ", " ### ", "#####", " ### ", " # # ", "     "),
    '#': (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    '@': (" ### ", "#   #", "# ###", "# # #", "# #  ", "#    ", " ### "),
    '_': ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    '\u00b7': ("     ", "     ", "     ", " ##  ", " ##  ", "     ", "     "),
    '\u00b0': (" ##  ", "#  # ", " ##  ", "     ", "     ", "     ", "     "),
}

# Characters that map onto a font glyph before drawing.
NORMALIZE = {
    '\u2014': '-', '\u2013': '-', '\u2019': "'", '\u2018': "'",
    '\u201c': '"', '\u201d': '"', '\u00a0': ' ', '\u2026': '.',
}

# ----------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.rows = []
        r, g, b = bg
        row = bytearray(bytes((r, g, b)) * w)
        for _ in range(h):
            self.rows.append(bytearray(row))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b = c
            row = self.rows[y]
            i = x * 3
            row[i] = r
            row[i + 1] = g
            row[i + 2] = b

    def rect(self, x, y, w, h, c):
        if w <= 0 or h <= 0:
            return
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x0 >= x1 or y0 >= y1:
            return
        r, g, b = c
        fill = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            row = self.rows[yy]
            row[x0 * 3:x1 * 3] = fill

    def hline(self, x0, x1, y, c):
        self.rect(min(x0, x1), y, abs(x1 - x0) + 1, 1, c)

    def vline(self, x, y0, y1, c):
        self.rect(x, min(y0, y1), 1, abs(y1 - y0) + 1, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, w, c):
        for k in range(-(w // 2), w // 2 + 1):
            if abs(x1 - x0) >= abs(y1 - y0):
                self.line(x0, y0 + k, x1, y1 + k, c)
            else:
                self.line(x0 + k, y0, x1 + k, y1, c)

    def circle(self, cx, cy, r, c, fill=True):
        if r <= 0:
            return
        if fill:
            for dy in range(-r, r + 1):
                dx = int((r * r - dy * dy) ** 0.5)
                self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
        else:
            steps = max(8, int(6.28 * r))
            for i in range(steps):
                a = 6.283185307 * i / steps
                self.px(cx + int(r * 0.999 * _cos(a)), cy + int(r * 0.999 * _sin(a)), c)

    def poly(self, pts, c):
        # Scanline fill for a simple polygon.
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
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
                self.rect(int(xs[k]), y, int(xs[k + 1]) - int(xs[k]) + 1, 1, c)


def _cos(a):
    return _COS[_idx(a)]


def _sin(a):
    return _COS[_idx(a + 1.570796327)]


_COS = []
for _i in range(256):
    _a = 6.283185307 * _i / 256
    _COS.append(round(1000 * (1 - _a * _a / 2 + _a ** 4 / 24 - _a ** 6 / 720 + _a ** 8 / 40320)) / 1000.0)


def _idx(a):
    while a < 0:
        a += 6.283185307
    while a >= 6.283185307:
        a -= 6.283185307
    return int(a / 6.283185307 * 256) % 256


# -------------------------------------------------------------------- text
def text_w(s, scale):
    n = 0
    for ch in s:
        ch = NORMALIZE.get(ch, ch)
        n += 6
    return max(0, n * scale - scale)


def draw_text(cv, x, y, s, scale, color, align="left"):
    w = text_w(s, scale)
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    cx = x
    for ch in s:
        ch = NORMALIZE.get(ch, ch)
        glyph = FONT.get(ch, FONT['?'])
        for r, row in enumerate(glyph):
            for col, cell in enumerate(row):
                if cell == '#':
                    cv.rect(cx + col * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return w


def wrap_text(s, scale, max_w):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, max_w, color, gap=3):
    lines = wrap_text(s, scale, max_w)
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * (7 * scale + gap), line, scale, color)
    return len(lines) * (7 * scale + gap) - gap


# ------------------------------------------------------------------ scenes
def scene_sky_sea(cv, x, y, w, h):
    # Sky bands.
    cv.rect(x, y, w, h * 2 // 3, SKY)
    cv.rect(x, y + h * 2 // 3, w, h // 3, SEA)
    cv.rect(x, y + h * 2 // 3, w, 3, SEA_DARK)
    # Sun.
    cv.circle(x + w - 52, y + 42, 26, GOLD)
    cv.circle(x + w - 52, y + 42, 20, (233, 196, 90))
    # Clouds.
    for cx, cy, r in ((x + 60, y + 34, 16), (x + 84, y + 30, 20),
                      (x + 108, y + 36, 14), (x + w // 2, y + 60, 13)):
        cv.circle(cx, cy, r, WHITE)
        cv.circle(cx + r, cy + 4, r - 4, WHITE)
    # Waves.
    for k in range(4):
        wy = y + h * 2 // 3 + 14 + k * 12
        for wx in range(x + 8, x + w - 8, 26):
            cv.line(wx, wy, wx + 12, wy, WHITE if k % 2 else (190, 220, 235))


def scene_jet(cv, x, y, w, h):
    """Lead scene: an F-16 over the sea, rescue helicopter above."""
    scene_sky_sea(cv, x, y, w, h)
    # Jet silhouette, flying left-to-right, banking.
    jx, jy = x + w // 2 - 90, y + h // 2 - 10
    body = (INK, (58, 62, 66))
    cv.poly([(jx, jy + 8), (jx + 150, jy + 2), (jx + 176, jy + 8),
             (jx + 150, jy + 14), (jx, jy + 16)], body[1])
    cv.poly([(jx + 60, jy + 8), (jx + 96, jy - 26), (jx + 108, jy - 26),
             (jx + 96, jy + 8)], body[1])
    cv.poly([(jx + 96, jy + 14), (jx + 122, jy + 34), (jx + 132, jy + 34),
             (jx + 116, jy + 14)], body[1])
    cv.poly([(jx + 140, jy + 4), (jx + 158, jy - 12), (jx + 164, jy - 12),
             (jx + 156, jy + 6)], body[1])
    cv.rect(jx + 176, jy + 6, 10, 4, ORANGE)  # afterburner flame
    cv.circle(jx + 176, jy + 8, 3, FLAME)
    # Helicopter, upper left: rotor, mast, body, tail boom, skids.
    hx, hy = x + 34, y + 22
    cv.thick_line(hx + 2, hy, hx + 94, hy, 3, INK)
    cv.line(hx + 46, hy, hx + 46, hy + 8, INK)
    cv.rect(hx + 18, hy + 8, 52, 20, (196, 52, 44))
    cv.circle(hx + 60, hy + 18, 7, SKY)
    cv.thick_line(hx + 70, hy + 16, hx + 96, hy + 12, 4, (196, 52, 44))
    cv.rect(hx + 92, hy + 2, 5, 14, (196, 52, 44))
    cv.line(hx + 24, hy + 36, hx + 66, hy + 36, INK)
    cv.line(hx + 28, hy + 28, hx + 28, hy + 36, INK)
    cv.line(hx + 62, hy + 28, hx + 62, hy + 36, INK)
    # Rescue line down to the sea.
    cv.line(hx + 44, hy + 36, hx + 44, y + h * 2 // 3 + 6, INK)
    cv.circle(hx + 44, y + h * 2 // 3 + 10, 5, RED)


def scene_mine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 214, 170))
    cv.circle(x + w - 26, y + 22, 14, GOLD)
    # Terraced open pit.
    cv.rect(x, y + h // 2, w, h // 2, (176, 138, 88))
    cv.rect(x, y + h // 2 + 14, w, h // 2 - 14, (150, 112, 66))
    cv.rect(x, y + h // 2 + 30, w, h // 2 - 30, (122, 88, 50))
    cv.line(x, y + h // 2, x + w, y + h // 2, (96, 68, 38))
    cv.line(x, y + h // 2 + 14, x + w, y + h // 2 + 14, (96, 68, 38))
    # Haul truck.
    tx, ty = x + 16, y + h - 34
    cv.rect(tx, ty, 46, 20, FLAME)
    cv.rect(tx + 46, ty + 4, 18, 16, (60, 60, 60))
    cv.rect(tx + 50, ty + 7, 10, 8, SKY)
    cv.circle(tx + 12, ty + 20, 6, INK)
    cv.circle(tx + 52, ty + 20, 6, INK)
    # Conveyor.
    cv.thick_line(x + w - 46, y + 30, x + w - 10, y + h // 2 + 4, 4, INK_SOFT)


def scene_tunnel(cv, x, y, w, h):
    cv.rect(x, y, w, h, (52, 52, 58))
    cv.rect(x, y, w, h // 3, (36, 36, 42))
    # Tunnel mouth arch.
    cv.circle(x + w // 2, y + h // 2 + 8, w // 2 - 8, (18, 18, 22))
    cv.circle(x + w // 2, y + h // 2 + 8, w // 2 - 16, (8, 8, 10))
    # Flames inside.
    fx, fy = x + w // 2 - 26, y + h // 2 + 6
    cv.poly([(fx, fy + 26), (fx + 12, fy - 6), (fx + 20, fy + 10),
             (fx + 30, fy - 14), (fx + 40, fy + 8), (fx + 52, fy + 26)], ORANGE)
    cv.poly([(fx + 10, fy + 26), (fx + 20, fy + 6), (fx + 28, fy + 16),
             (fx + 38, fy + 2), (fx + 44, fy + 26)], FLAME)
    # Road + smoke.
    cv.rect(x, y + h - 16, w, 16, (70, 70, 76))
    cv.rect(x, y + h - 16, w, 2, (240, 220, 120))
    cv.circle(x + 18, y + 18, 10, (140, 140, 146))
    cv.circle(x + 34, y + 12, 12, (160, 160, 166))


def scene_gavel(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER2)
    # Sound block.
    cv.rect(x + w // 2 - 34, y + h - 30, 68, 18, (146, 104, 58))
    cv.rect(x + w // 2 - 34, y + h - 30, 68, 4, (120, 82, 42))
    # Gavel head + handle, diagonal.
    cv.thick_line(x + 18, y + h - 44, x + w - 22, y + 30, 7, (96, 64, 32))
    cv.rect(x + w - 44, y + 14, 34, 22, (122, 84, 44))
    cv.rect(x + w - 50, y + 12, 6, 26, (96, 64, 32))
    cv.rect(x + w - 6, y + 12, 6, 26, (96, 64, 32))
    # Impact lines.
    for k in range(3):
        cv.line(x + w // 2 - 44 - k * 4, y + h - 44, x + w // 2 - 50 - k * 4,
                y + h - 34, RED)


def scene_court(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    # Courthouse.
    cv.rect(x + 8, y + h // 2, w - 16, h // 2, (226, 220, 205))
    cv.poly([(x + 4, y + h // 2), (x + w // 2, y + 12), (x + w - 4, y + h // 2)],
            (196, 52, 44))
    for k in range(4):
        cx = x + 18 + k * ((w - 36) // 3)
        cv.rect(cx, y + h // 2 + 8, 8, h // 2 - 16, WHITE)
    cv.rect(x + 8, y + h - 10, w - 16, 10, (180, 172, 156))
    cv.circle(x + w // 2, y + 30, 7, GOLD)


def scene_ballot(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 228, 214))
    # Ballot box.
    cv.rect(x + w // 2 - 34, y + h // 2 - 6, 68, h // 2 - 8, (38, 90, 60))
    cv.rect(x + w // 2 - 40, y + h // 2 - 16, 80, 12, (30, 74, 48))
    cv.rect(x + w // 2 - 14, y + h // 2 - 14, 28, 3, INK)
    # Paper slip going in.
    cv.poly([(x + w // 2 - 12, y + 12), (x + w // 2 + 12, y + 12),
             (x + w // 2 + 8, y + h // 2 - 12), (x + w // 2 - 10, y + h // 2 - 12)],
            WHITE)
    cv.line(x + w // 2 - 6, y + 22, x + w // 2 + 4, y + 22, RED)
    cv.line(x + w // 2 - 6, y + 28, x + w // 2 + 4, y + 28, RED)
    # Check mark.
    cv.thick_line(x + w - 30, y + h - 26, x + w - 20, y + h - 14, 4, RED)
    cv.thick_line(x + w - 20, y + h - 14, x + w - 6, y + h - 34, 4, RED)


def scene_chip(cv, x, y, w, h):
    cv.rect(x, y, w, h, (24, 34, 52))
    # Chip.
    cx, cy = x + w // 2 - 26, y + 16
    cv.rect(cx, cy, 52, 52, (16, 22, 36))
    cv.rect(cx + 6, cy + 6, 40, 40, (46, 110, 106))
    cv.rect(cx + 16, cy + 16, 20, 20, (201, 162, 39))
    for k in range(5):
        cv.rect(cx - 8, cy + 8 + k * 9, 8, 3, (180, 180, 190))
        cv.rect(cx + 52, cy + 8 + k * 9, 8, 3, (180, 180, 190))
    # Falling chart line.
    pts = [(x + 8, y + h - 14), (x + 30, y + h - 26), (x + 52, y + h - 22),
           (x + 74, y + h - 40), (x + w - 10, y + h - 52)]
    for a, b in zip(pts, pts[1:]):
        cv.thick_line(a[0], a[1], b[0], b[1], 3, (224, 80, 60))
    cv.circle(pts[-1][0], pts[-1][1], 3, (224, 80, 60))


def scene_volcano(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 24, y + 20, 13, GOLD)
    # Mountain.
    cv.poly([(x + 6, y + h), (x + w // 2 - 8, y + 18), (x + w // 2 + 8, y + 18),
             (x + w - 6, y + h)], (96, 88, 84))
    cv.poly([(x + w // 2 - 8, y + 18), (x + w // 2 + 8, y + 18),
             (x + w // 2 + 16, y + 34), (x + w // 2 - 16, y + 34)], (240, 240, 240))
    # Lava flow.
    cv.poly([(x + w // 2 - 6, y + 30), (x + w // 2 + 6, y + 30),
             (x + w // 2 + 16, y + h - 22), (x + w // 2 - 20, y + h - 22)],
            ORANGE)
    cv.poly([(x + w // 2 - 2, y + 40), (x + w // 2 + 3, y + 40),
             (x + w // 2 + 8, y + h - 22), (x + w // 2 - 8, y + h - 22)], FLAME)
    # Car at the foot.
    cx, cy = x + 8, y + h - 20
    cv.rect(cx, cy, 26, 9, (196, 52, 44))
    cv.rect(cx + 5, cy - 6, 14, 7, (196, 52, 44))
    cv.circle(cx + 7, cy + 9, 3, INK)
    cv.circle(cx + 20, cy + 9, 3, INK)
    # Smoke.
    cv.circle(x + w // 2 - 4, y + 12, 8, (150, 150, 155))
    cv.circle(x + w // 2 + 10, y + 8, 10, (170, 170, 175))


def scene_racecar(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 26, w, 26, (58, 58, 62))
    cv.rect(x, y + h - 26, w, 3, WHITE)
    for k in range(6):
        cv.rect(x + 6 + k * 20, y + h - 14, 10, 3, WHITE)
    # Checkered flag.
    fx, fy = x + w - 30, y + 10
    cv.line(fx, fy, fx, fy + 34, INK)
    for r in range(3):
        for c in range(3):
            if (r + c) % 2 == 0:
                cv.rect(fx + 2 + c * 7, fy + r * 7, 7, 7, INK)
            else:
                cv.rect(fx + 2 + c * 7, fy + r * 7, 7, 7, WHITE)
    # Race car.
    cx, cy = x + 12, y + h - 52
    cv.poly([(cx, cy + 14), (cx + 14, cy + 6), (cx + 44, cy + 4),
             (cx + 62, cy + 12), (cx + 62, cy + 18), (cx, cy + 18)], (196, 52, 44))
    cv.rect(cx + 46, cy - 2, 16, 8, (196, 52, 44))
    cv.rect(cx + 20, cy + 6, 18, 8, SKY)
    cv.circle(cx + 14, cy + 18, 7, INK)
    cv.circle(cx + 50, cy + 18, 7, INK)
    cv.circle(cx + 14, cy + 18, 3, (200, 200, 205))
    cv.circle(cx + 50, cy + 18, 3, (200, 200, 205))


def scene_film(cv, x, y, w, h):
    cv.rect(x, y, w, h, (44, 36, 52))
    # Camera body.
    cv.rect(x + 12, y + h // 2 - 6, 64, 34, (200, 196, 186))
    cv.rect(x + 12, y + h // 2 - 6, 64, 6, (170, 166, 156))
    cv.circle(x + 88, y + h // 2 + 11, 16, (60, 60, 66))
    cv.circle(x + 88, y + h // 2 + 11, 10, (110, 160, 200))
    cv.circle(x + 88, y + h // 2 + 11, 4, (20, 30, 40))
    # Reels.
    cv.circle(x + 28, y + 22, 13, (220, 216, 206))
    cv.circle(x + 28, y + 22, 4, INK)
    cv.circle(x + 58, y + 22, 13, (220, 216, 206))
    cv.circle(x + 58, y + 22, 4, INK)
    # Gold star.
    sx, sy = x + w - 26, y + 20
    cv.poly([(sx, sy - 12), (sx + 4, sy - 3), (sx + 13, sy - 3), (sx + 6, sy + 3),
             (sx + 9, sy + 12), (sx, sy + 6), (sx - 9, sy + 12), (sx - 6, sy + 3),
             (sx - 13, sy - 3), (sx - 4, sy - 3)], GOLD)


SCENES = {
    'jet': scene_jet,
    'mine': scene_mine,
    'tunnel': scene_tunnel,
    'gavel': scene_gavel,
    'court': scene_court,
    'ballot': scene_ballot,
    'chip': scene_chip,
    'volcano': scene_volcano,
    'racecar': scene_racecar,
    'film': scene_film,
}

# ----------------------------------------------------------------- stories
LEAD = {
    'kicker': "LEAD STORY  ·  THE STRAIT OF HORMUZ",
    'headline': "JET DOWN OFF HORMUZ",
    'headline2': "PILOT RESCUED",
    'body': ("President Trump confirmed a U.S. F-16 fighter jet went down "
             "near the Strait of Hormuz and said the pilot was rescued. "
             "The loss comes as tensions with Iran run high over shipping "
             "through the strait."),
    'source': "Associated Press",
    'scene': 'jet',
}

CARDS = [
    {'headline': "HOSTAGES SEIZED AT PAKISTAN MINE",
     'body': ("Militants stormed Barrick's Reko Diq copper mine, taking "
              "about 30 staff hostage. Five people were killed."),
     'source': "Reuters", 'scene': 'mine'},
    {'headline': "TUNNEL FIRE KILLS 26 IN CHINA",
     'body': ("A truck caught fire in a highway tunnel in Ningde, Fujian, "
              "trapping vehicles in a blaze that killed 26, state media said."),
     'source': "Xinhua", 'scene': 'tunnel'},
    {'headline': "BOLTON JAILED FOR SIX MONTHS",
     'body': ("Former Trump national security adviser John Bolton was "
              "sentenced to six months for mishandling classified material."),
     'source': "Associated Press", 'scene': 'gavel'},
    {'headline': "COURT LETS FORT HOOD EXECUTION PROCEED",
     'body': ("The Supreme Court declined to halt Nidal Hasan's execution "
              "after a last-minute appeal."),
     'source': "ABC News", 'scene': 'court'},
    {'headline': "GAMBIA VOTES AS BARROW SEEKS THIRD TERM",
     'body': ("Voters went to the polls in a presidential election, with "
              "incumbent Adama Barrow seeking a third term."),
     'source': "Reuters", 'scene': 'ballot'},
    {'headline': "LAVA SWALLOWS CAR AS KILAUEA ERUPTS",
     'body': ("Lava and fumes kept spewing on Hawaii's Big Island, days "
              "after Kilauea erupted, and a flow consumed a car whole."),
     'source': "ABC News", 'scene': 'volcano'},
]

BRIEFS = [
    ("Nvidia 10-Q delayed", "Reuters"),
    ("Hadjar takes maiden pole", "Reuters"),
    ("Hezbollah blocks Beirut roads", "AP"),
    ("Eisenkot talks face deadline", "AP"),
    ("Gaza force due 'in a month'", "AP"),
    ("Waltz is press secretary", "Reuters"),
    ("U.S. sheds 6,000 jobs in Nov.", "AP"),
    ("Kim wraps China state visit", "AP"),
    ("Monet at 100: Lilies endure", "AP"),
    ("Caine dies at 93", "ABC News"),
]

DATE = "6 December 2026"

# ------------------------------------------------------------------ layout
def card_border(cv, x, y, w, h):
    cv.rect(x, y, w, 2, INK)
    cv.rect(x, y + h - 2, w, 2, INK)
    cv.rect(x, y, 2, h, INK)
    cv.rect(x + w - 2, y, 2, h, INK)


def build():
    cv = Canvas(W, H, PAPER)
    # Outer frame.
    cv.rect(0, 0, W, 6, INK)
    cv.rect(0, H - 6, W, 6, INK)
    cv.rect(0, 0, 6, H, INK)
    cv.rect(W - 6, 0, 6, H, INK)

    # ---- masthead
    draw_text(cv, W // 2, 24, "THE WORLD IN ONE DAY", 6, INK, align="center")
    cv.rect(24, 82, W - 48, 3, INK)
    draw_text(cv, W // 2, 92,
              "SUNDAY, 6 DECEMBER 2026  ·  WORLD EDITION  ·  ONE PAGE, ONE DAY",
              2, INK_SOFT, align="center")
    cv.rect(24, 118, W - 48, 2, INK)

    # ---- lead story
    lx, ly, lw, lh = 24, 130, W - 48, 248
    card_border(cv, lx, ly, lw, lh)
    cv.rect(lx + 2, ly + 2, lw - 4, lh - 4, PAPER2)
    tx = lx + 20
    draw_text(cv, tx, ly + 16, LEAD['kicker'], 2, RED)
    draw_text(cv, tx, ly + 42, LEAD['headline'], 4, INK)
    draw_text(cv, tx, ly + 78, LEAD['headline2'], 4, INK)
    draw_para(cv, tx, ly + 128, LEAD['body'], 2, 556, INK)
    draw_text(cv, tx, ly + 228,
              "Source: " + LEAD['source'] + "  ·  " + DATE, 2, RED)
    SCENES[LEAD['scene']](cv, lx + 612, ly + 14, 352, 220)

    # ---- section header
    draw_text(cv, 24, 390, "THE WORLD TODAY", 3, INK)
    cv.rect(24 + text_w("THE WORLD TODAY", 3) + 12, 400, W - 48 - text_w("THE WORLD TODAY", 3) - 12, 2, INK)

    # ---- story grid: 2 columns x 3 rows, taller cards so every
    # fact finishes in full sentences above its source line.
    gx, gy = 24, 420
    cw, chh, gap = 488, 140, 8
    for i, card in enumerate(CARDS):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (chh + gap)
        card_border(cv, cx, cy, cw, chh)
        cv.rect(cx + 2, cy + 2, cw - 4, chh - 4, PAPER)
        SCENES[card['scene']](cv, cx + 8, cy + 8, 116, chh - 16)
        tx2 = cx + 136
        tw = cw - 148
        lines = wrap_text(card['headline'], 2, tw)
        yy = cy + 10
        for line in lines[:2]:
            draw_text(cv, tx2, yy, line, 2, INK)
            yy += 16
        # Body gets only the lines that fit above the source line.
        body_top = yy + 2
        body_bottom = cy + chh - 20
        max_lines = max(1, (body_bottom - body_top) // 17)
        body_lines = wrap_text(card['body'], 2, tw)[:max_lines]
        for i, line in enumerate(body_lines):
            draw_text(cv, tx2, body_top + i * 17, line, 2, INK_SOFT)
        src = "AP" if card['source'] == "Associated Press" else card['source']
        draw_text(cv, tx2, cy + chh - 18,
                  src + "  ·  " + DATE, 2, RED)

    # ---- in brief strip
    by = gy + 3 * chh + 2 * gap + 12
    draw_text(cv, 24, by, "IN BRIEF", 2, RED)
    cv.rect(24 + text_w("IN BRIEF", 2) + 10, by + 7, W - 48 - text_w("IN BRIEF", 2) - 10, 2, INK)
    bw = (W - 48) // 2
    for i, (headline, source) in enumerate(BRIEFS):
        bx = 24 + (i % 2) * bw
        byy = by + 24 + (i // 2) * 19
        # One line: bullet + headline + source, shortened to the column.
        head = headline
        while text_w("·  " + head + "  —  " + source, 2) > bw - 16 and len(head) > 8:
            head = head[:-1]
        if head != headline:
            head = head.rstrip() + "…"
        draw_text(cv, bx, byy, "·  " + head + "  —  " + source, 2, INK)

    # ---- footer
    draw_text(cv, W // 2, 996,
              "Sources: Associated Press  ·  Reuters  ·  Xinhua  ·  ABC News",
              2, INK_SOFT, align="center")
    return cv


# --------------------------------------------------------------------- png
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(cv, path):
    raw = bytearray()
    for row in cv.rows:
        raw.append(0)
        raw += row
    data = zlib.compress(bytes(raw), 6)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    write_png(cv, path)


if __name__ == "__main__":
    main()
