#!/usr/bin/env python3
"""Render the 26 November 2026 world-news front page, 1024x1024 PNG.
Stdlib only: zlib + struct for the PNG writer, a hand-made 5x7 bitmap font.
Deterministic: same bytes on every run.
"""
import os
import random
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
RED = (179, 35, 27)
NAVY = (31, 58, 95)
GOLD = (200, 162, 74)
GREY = (107, 107, 107)
LIGHT = (232, 224, 205)
WHITE = (255, 253, 247)
TEAL = (23, 110, 102)

FONT = {
    'A': ('01110', '10001', '10001', '11111', '10001', '10001', '10001'),
    'B': ('11110', '10001', '10001', '11110', '10001', '10001', '11110'),
    'C': ('01110', '10001', '10000', '10000', '10000', '10001', '01110'),
    'D': ('11100', '10010', '10001', '10001', '10001', '10010', '11100'),
    'E': ('11111', '10000', '10000', '11110', '10000', '10000', '11111'),
    'F': ('11111', '10000', '10000', '11110', '10000', '10000', '10000'),
    'G': ('01110', '10001', '10000', '10111', '10001', '10001', '01111'),
    'H': ('10001', '10001', '10001', '11111', '10001', '10001', '10001'),
    'I': ('01110', '00100', '00100', '00100', '00100', '00100', '01110'),
    'J': ('00111', '00010', '00010', '00010', '00010', '10010', '01100'),
    'K': ('10001', '10010', '10100', '11000', '10100', '10010', '10001'),
    'L': ('10000', '10000', '10000', '10000', '10000', '10000', '11111'),
    'M': ('10001', '11011', '10101', '10101', '10001', '10001', '10001'),
    'N': ('10001', '11001', '10101', '10011', '10001', '10001', '10001'),
    'O': ('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
    'P': ('11110', '10001', '10001', '11110', '10000', '10000', '10000'),
    'Q': ('01110', '10001', '10001', '10001', '10101', '10010', '01101'),
    'R': ('11110', '10001', '10001', '11110', '10100', '10010', '10001'),
    'S': ('01111', '10000', '10000', '01110', '00001', '00001', '11110'),
    'T': ('11111', '00100', '00100', '00100', '00100', '00100', '00100'),
    'U': ('10001', '10001', '10001', '10001', '10001', '10001', '01110'),
    'V': ('10001', '10001', '10001', '10001', '10001', '01010', '00100'),
    'W': ('10001', '10001', '10001', '10101', '10101', '11011', '10001'),
    'X': ('10001', '10001', '01010', '00100', '01010', '10001', '10001'),
    'Y': ('10001', '10001', '01010', '00100', '00100', '00100', '00100'),
    'Z': ('11111', '00001', '00010', '00100', '01000', '10000', '11111'),
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00110', '01000', '10000', '11111'),
    '3': ('11111', '00010', '00100', '00010', '00001', '10001', '01110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '11110', '00001', '00001', '10001', '01110'),
    '6': ('00110', '01000', '10000', '11110', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00010', '01100'),
    ' ': ('00000', '00000', '00000', '00000', '00000', '00000', '00000'),
    '.': ('00000', '00000', '00000', '00000', '00000', '01100', '01100'),
    ',': ('00000', '00000', '00000', '00000', '01100', '00100', '01000'),
    '-': ('00000', '00000', '00000', '01110', '00000', '00000', '00000'),
    '%': ('11001', '10010', '00100', '01000', '01001', '10011', '00000'),
    ':': ('00000', '01100', '01100', '00000', '01100', '01100', '00000'),
    "'": ('00100', '00100', '01000', '00000', '00000', '00000', '00000'),
    '/': ('00001', '00010', '00010', '00100', '01000', '01000', '10000'),
    '(': ('00010', '00100', '01000', '01000', '01000', '00100', '00010'),
    ')': ('01000', '00100', '00010', '00010', '00010', '00100', '01000'),
    '&': ('01100', '10010', '10100', '01000', '10101', '10010', '01101'),
    '+': ('00000', '00100', '00100', '01110', '00100', '00100', '00000'),
    '$': ('00100', '01111', '10100', '01110', '00101', '11110', '00100'),
    '!': ('00100', '00100', '00100', '00100', '00100', '00000', '00100'),
    '?': ('01110', '10001', '00001', '00110', '00100', '00000', '00100'),
    '=': ('00000', '00000', '01110', '00000', '01110', '00000', '00000'),
    '*': ('00000', '00100', '10101', '01110', '10101', '00100', '00000'),
    '"': ('01010', '01010', '00000', '00000', '00000', '00000', '00000'),
    ';': ('00000', '01100', '01100', '00000', '01100', '00100', '01000'),
    '#': ('01010', '01010', '11111', '01010', '11111', '01010', '01010'),
    '<': ('00010', '00100', '01000', '10000', '01000', '00100', '00010'),
    '>': ('01000', '00100', '00010', '00001', '00010', '00100', '01000'),
    '[': ('01110', '01000', '01000', '01000', '01000', '01000', '01110'),
    ']': ('01110', '00010', '00010', '00010', '00010', '00010', '01110'),
    '_': ('00000', '00000', '00000', '00000', '00000', '00000', '11111'),
    '~': ('00000', '00000', '01001', '10110', '00000', '00000', '00000'),
    '@': ('01110', '10001', '10111', '10101', '10110', '10000', '01110'),
    '|': ('00100', '00100', '00100', '00100', '00100', '00100', '00100'),
    'x': ('00000', '00000', '10001', '01010', '00100', '01010', '10001'),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_width, scale):
    words = s.split(' ')
    lines = []
    cur = ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg[0:1] * 0)  # placeholder, replaced below
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            for xx in range(x, x + w):
                if 0 <= xx < self.w:
                    i = (yy * self.w + xx) * 3
                    self.px[i] = c[0]
                    self.px[i + 1] = c[1]
                    self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, thick=1):
        for t in range(thick):
            self.rect(x, y + t, w, 1, c)

    def vline(self, x, y, h, c, thick=1):
        for t in range(thick):
            self.rect(x + t, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for t in range(thick):
                self.put(x, y + t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.put(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.put(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        xs = sorted([x0, x1, x2])
        for yy in range(min(y0, y1, y2), max(y0, y1, y2) + 1):
            pts = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    t = (yy - ay) / (by - ay)
                    pts.append(ax + t * (bx - ax))
            if len(pts) >= 2:
                lo, hi = int(min(pts)), int(max(pts))
                for xx in range(lo, hi + 1):
                    self.put(xx, yy, c)

    def text(self, x, y, s, c, scale=1):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, c, scale=1):
        w = text_width(s, scale)
        self.text((self.w - w) // 2, y, s, c, scale)

    def text_right(self, x, y, s, c, scale=1):
        w = text_width(s, scale)
        self.text(x - w, y, s, c, scale)


def chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def save_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    comp = zlib.compress(bytes(raw), 6)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ---------- drawn scenes (13) ----------

def scene_chart(cv, x, y, w, h):
    """NVIDIA stock chart: -8% plunge after a +31.5% surge."""
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, NAVY)
    cv.rect(x + 1, y + 1, w - 2, h - 2, (235, 240, 246))
    # axes
    cv.vline(x + 8, y + 6, h - 14, INK)
    cv.hline(x + 8, y + h - 8, w - 16, INK)
    # surge line up, then plunge down
    pts = []
    n = 9
    for i in range(n):
        px = x + 10 + i * (w - 22) // (n - 1)
        if i < 5:
            py = y + h - 14 - int((i / 4.0) * (h * 0.55))
        else:
            py = y + h - 14 - int((h * 0.55) - ((i - 4) / 4.0) * (h * 0.50))
        pts.append((px, py))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 2)
    cv.circle(pts[4][0], pts[4][1], 3, RED)
    cv.circle(pts[-1][0], pts[-1][1], 3, RED)
    cv.text(x + 10, y + 4, '+31.5%', RED, 1)
    cv.text(x + w - 34, y + h - 20, '-8%', RED, 1)


def scene_satellite(cv, x, y, w, h):
    """NATO space defence: satellite over Earth."""
    cv.rect(x, y, w, h, NAVY)
    for i in range(14):
        sx = x + 4 + (i * 37) % (w - 8)
        sy = y + 4 + (i * 23) % (h // 3)
        cv.put(sx, sy, WHITE)
    # orbit ellipse
    for a in range(0, 360, 4):
        import math
        ox = x + w // 2 + int((w * 0.42) * math.cos(math.radians(a)))
        oy = y + h // 2 + int((h * 0.30) * math.sin(math.radians(a)))
        cv.put(ox, oy, GOLD)
    # earth (fully inside the scene)
    cv.circle(x + w // 2, y + h - 20, w // 8, TEAL)
    cv.circle(x + w // 2 - 5, y + h - 24, w // 16, (90, 170, 120))
    # satellite body + panels
    bx, by = x + w // 2 - 4, y + h // 3
    cv.rect(bx - 16, by - 3, 14, 6, GOLD)
    cv.rect(bx + 2, by - 3, 14, 6, GOLD)
    cv.rect(bx, by - 5, 8, 10, WHITE)
    cv.line(bx + 4, by - 5, bx + 14, by - 14, GOLD, 1)


def scene_tanker(cv, x, y, w, h):
    """Houthi strike on Ras Tanura: tanker + refinery, smoke."""
    cv.rect(x, y, w, h, (250, 225, 190))
    # sky smoke
    cv.circle(x + w // 4, y + h // 5, 8, GREY)
    cv.circle(x + w // 4 + 12, y + h // 5 - 4, 6, (140, 140, 140))
    cv.circle(x + w // 4 + 22, y + h // 5 + 2, 5, GREY)
    # refinery towers
    for i, tx in enumerate((x + 8, x + 22, x + 36)):
        cv.rect(tx, y + h // 3, 8, h // 2, INK)
        cv.rect(tx - 2, y + h // 3 - 4, 12, 4, INK)
    # tanker hull
    cv.rect(x + w // 2 - 2, y + h // 2, w // 3, h // 6, RED)
    cv.rect(x + w // 2 + 4, y + h // 2 - 10, 12, 10, WHITE)
    cv.rect(x + w // 2 + 8, y + h // 2 - 18, 4, 8, INK)
    # sea
    for wy in range(y + h - 10, y + h - 2, 3):
        cv.hline(x + 4, wy, w - 8, NAVY)
    cv.text(x + 4, y + 4, 'RAS TANURA', RED, 1)


def scene_gaza(cv, x, y, w, h):
    """Gaza skyline, smoke over buildings."""
    cv.rect(x, y, w, h, (238, 228, 210))
    for bx in range(x + 4, x + w - 10, 12):
        bh = 10 + ((bx * 7) % 18)
        cv.rect(bx, y + h - 8 - bh, 9, bh, INK)
        cv.rect(bx + 2, y + h - 6 - bh, 2, 2, GOLD)
    cv.circle(x + w // 3, y + 8, 7, GREY)
    cv.circle(x + w // 3 + 10, y + 5, 5, (150, 150, 150))
    cv.circle(x + 2 * w // 3, y + 12, 5, GREY)


def scene_parade(cv, x, y, w, h):
    """Macy's 100th Thanksgiving parade: balloons over a street."""
    cv.rect(x, y, w, h, (214, 232, 244))
    # buildings
    cv.rect(x + 2, y + h // 2, 10, h // 2, NAVY)
    cv.rect(x + w - 12, y + h // 3, 10, 2 * h // 3, NAVY)
    # street
    cv.rect(x, y + 3 * h // 4, w, h // 4, (90, 90, 90))
    cv.hline(x + 4, y + 7 * h // 8, w - 8, GOLD)
    # balloons
    cv.circle(x + w // 3, y + h // 4, 9, RED)
    cv.circle(x + 2 * w // 3, y + h // 5, 7, GOLD)
    cv.circle(x + w // 2, y + h // 3, 6, TEAL)
    cv.line(x + w // 3, y + h // 4 + 9, x + w // 3 - 4, y + 3 * h // 4, INK, 1)
    cv.line(x + 2 * w // 3, y + h // 5 + 7, x + 2 * w // 3 + 4, y + 3 * h // 4, INK, 1)
    # confetti
    for i in range(16):
        cx = x + 3 + (i * 29) % (w - 6)
        cy = y + 3 + (i * 17) % (h // 2)
        cv.put(cx, cy, [RED, GOLD, NAVY, TEAL][i % 4])


def scene_containers(cv, x, y, w, h):
    """Tariffs: stacked shipping containers."""
    cv.rect(x, y, w, h, WHITE)
    cols = [RED, NAVY, GOLD, TEAL]
    for r in range(3):
        for c in range(3):
            bx = x + 3 + c * (w // 3)
            by = y + 4 + r * (h // 3)
            cv.rect(bx, by, w // 3 - 4, h // 3 - 5, cols[(r + c) % 4])
            cv.vline(bx + 4, by + 2, h // 3 - 9, WHITE)
            cv.vline(bx + 9, by + 2, h // 3 - 9, WHITE)


def scene_shanghai(cv, x, y, w, h):
    """Shanghai skyline at dusk."""
    cv.rect(x, y, w, h, (30, 32, 48))
    for i in range(10):
        sx = x + 3 + (i * 31) % (w - 6)
        sy = y + 3 + (i * 19) % (h // 4)
        cv.put(sx, sy, WHITE)
    towers = [(6, 26, 8), (18, 40, 7), (30, 18, 9), (44, 34, 6)]
    for tx, th, tw in towers:
        cv.rect(x + tx, y + h - 6 - th, tw, th, (70, 78, 100))
        cv.rect(x + tx + 2, y + h - 4 - th, 2, 2, GOLD)
    # oriental pearl tower
    cv.vline(x + w - 14, y + 8, h - 14, (120, 130, 160), 2)
    cv.circle(x + w - 13, y + h // 3, 5, RED)
    cv.circle(x + w - 13, y + h // 2, 4, RED)


def scene_rocket(cv, x, y, w, h):
    """Shenzhou-24 launch to Tiangong."""
    cv.rect(x, y, w, h, NAVY)
    for i in range(12):
        sx = x + 4 + (i * 41) % (w - 8)
        sy = y + 4 + (i * 27) % (h // 2)
        cv.put(sx, sy, WHITE)
    rx = x + w // 2
    cv.rect(rx - 5, y + h // 4, 10, h // 2, WHITE)
    cv.triangle(rx - 5, y + h // 4, rx + 5, y + h // 4, rx, y + h // 4 - 12, RED)
    cv.rect(rx - 9, y + h // 2, 4, 12, RED)
    cv.rect(rx + 5, y + h // 2, 4, 12, RED)
    cv.triangle(rx - 4, y + 3 * h // 4, rx + 4, y + 3 * h // 4, rx, y + h - 4, GOLD)
    cv.circle(rx, y + h // 3, 2, NAVY)


def scene_temple(cv, x, y, w, h):
    """India: temple dome and pillars."""
    cv.rect(x, y, w, h, (244, 226, 190))
    cv.circle(x + w // 2, y + h // 3, 10, GOLD)
    cv.rect(x + w // 2 - 12, y + h // 3, 24, 4, GOLD)
    for i in range(4):
        px = x + 6 + i * (w // 4)
        cv.rect(px, y + h // 2, 5, h // 3, INK)
    cv.rect(x + 4, y + 5 * h // 6, w - 8, 4, INK)
    cv.circle(x + w // 2, y + 6, 5, RED)


def scene_himalaya(cv, x, y, w, h):
    """Nepal: Himalaya peaks with snow caps."""
    cv.rect(x, y, w, h, (216, 232, 240))
    cv.triangle(x + 2, y + h - 6, x + w // 3, y + h // 4, x + 2 * w // 3 - 6, y + h - 6, (120, 130, 150))
    cv.triangle(x + w // 3, y + h - 6, x + 2 * w // 3, y + h // 6, x + w - 4, y + h - 6, (90, 100, 130))
    cv.triangle(x + 2 * w // 3 - 8, y + h // 4 + 4, x + 2 * w // 3 + 4, y + h // 6 + 2, x + 2 * w // 3 + 16, y + h // 4 + 4, WHITE)
    cv.triangle(x + w // 3 - 6, y + h // 4 + 6, x + w // 3 + 6, y + h // 4 - 2, x + w // 3 + 18, y + h // 4 + 6, WHITE)


def scene_factory(cv, x, y, w, h):
    """Bangladesh garment factory."""
    cv.rect(x, y, w, h, (240, 234, 214))
    cv.rect(x + 4, y + h // 3, w - 8, h // 2, RED)
    cv.rect(x + w - 12, y + 6, 6, h // 3, INK)
    cv.circle(x + w - 9, y + 4, 4, GREY)
    for i in range(3):
        wx = x + 8 + i * (w // 3)
        cv.rect(wx, y + h // 2, 8, 8, WHITE)


def scene_helicopter(cv, x, y, w, h):
    """Colombia rescue helicopter."""
    cv.rect(x, y, w, h, (214, 228, 236))
    hx, hy = x + w // 2, y + h // 2
    cv.hline(hx - 18, hy - 12, 36, INK, 2)
    cv.circle(hx, hy, 9, NAVY)
    cv.rect(hx + 8, hy - 3, 14, 5, NAVY)
    cv.line(hx + 20, hy, hx + 26, hy - 6, INK, 2)
    cv.line(hx - 4, hy + 8, hx - 8, hy + 16, INK, 2)
    cv.line(hx + 4, hy + 8, hx + 8, hy + 16, INK, 2)
    cv.rect(hx - 8, hy - 4, 6, 5, WHITE)


def scene_court(cv, x, y, w, h):
    """France: courthouse columns."""
    cv.rect(x, y, w, h, (236, 230, 214))
    cv.triangle(x + 4, y + 8, x + w // 2, y + 2, x + w - 4, y + 8, INK)
    cv.rect(x + 4, y + 8, w - 8, 3, INK)
    for i in range(4):
        px = x + 8 + i * (w // 4)
        cv.rect(px, y + 12, 5, h - 22, INK)
    cv.rect(x + 4, y + h - 10, w - 8, 4, INK)


def draw_world_map(cv, x, y, w, h):
    """Stylised world map with 10 story markers."""
    cv.rect(x, y, w, h, (222, 234, 240))
    # rough continents as blobs
    blobs = [
        (x + 8, y + 18, 60, 30), (x + 74, y + 10, 46, 22),  # N America / Greenland
        (x + 40, y + 52, 30, 22),                            # S America
        (x + 150, y + 14, 40, 26),                           # Europe
        (x + 150, y + 44, 34, 30),                           # Africa
        (x + 200, y + 12, 70, 34),                           # Asia
        (x + 230, y + 52, 22, 12),                           # SE Asia / Indonesia
        (x + 280, y + 56, 30, 14),                           # Australia
    ]
    for bx, by, bw, bh in blobs:
        cv.rect(bx, by, bw, bh, (120, 150, 120))
    markers = [
        ('NYC', 0.10), ('RIYADH', 0.52), ('GAZA', 0.50), ('KYIV', 0.47),
        ('SHANGHAI', 0.80), ('DELHI', 0.70), ('KATHMANDU', 0.73),
        ('LONDON', 0.44), ('PARIS', 0.45), ('ISLAMABAD', 0.68),
    ]
    mx = [0.10, 0.52, 0.50, 0.47, 0.80, 0.70, 0.73, 0.44, 0.45, 0.68]
    my = [0.30, 0.45, 0.48, 0.25, 0.35, 0.55, 0.50, 0.20, 0.28, 0.48]
    for (name, _), fx, fy in zip(markers, mx, my):
        px = x + int(fx * w)
        py = y + int(fy * h)
        cv.circle(px, py, 3, RED)
        cv.circle(px, py, 5, RED, fill=False)
    cv.text(x + 4, y + h - 10, 'WORLD MAP — 10 MARKED STORIES', NAVY, 1)


def add_grain(cv, density=0.012, seed=20261126):
    rng = random.Random(seed)
    n = int(cv.w * cv.h * density)
    for _ in range(n):
        x = rng.randrange(cv.w)
        y = rng.randrange(cv.h)
        v = rng.choice((-6, -4, 4, 6))
        i = (y * cv.w + x) * 3
        for k in range(3):
            nv = cv.px[i + k] + v
            cv.px[i + k] = 0 if nv < 0 else (255 if nv > 255 else nv)


# ---------- layout ----------

HEROES = [
    {
        'kicker': 'HERO 1 - PEAK STORY - 26 NOV 2026',
        'headline': 'NVIDIA -8% AS CONGRESS PROBES TRUMP ROLE',
        'body': [
            'Shares fell almost 8% on Tue 25 Nov as US lawmakers',
            'questioned Trump\'s role in bringing Jensen Huang',
            'back as CEO, under two weeks after he resigned',
            'amid a suspected China spy affair via Megaspeed.',
            'Contrast: +31.5% on Mon 23 Nov when Huang returned.',
            'The US attorney general dodged Nvidia questions.',
        ],
        'sure': 'HOW SURE: HIGH - VERIFIED 26 NOV',
        'scene': scene_chart,
    },
    {
        'kicker': 'HERO 2 - RUSSIA / UKRAINE - 26 NOV 2026',
        'headline': 'RUSSIA: NEARLY 500,000 DEAD - NATO VOWS SPACE DEFENCE',
        'body': [
            'Russia\'s own figures: nearly 500,000 troops dead',
            'in the Ukraine war. NATO pledges to defend space',
            'after reports of a Russian nuclear-armed satellite',
            'launch within 60 days. Rutte: allies will defend',
            'themselves in space. Zaporizhzhia hit: 2 dead, 40 hurt.',
        ],
        'sure': 'HOW SURE: HIGH - VERIFIED 26 NOV',
        'scene': scene_satellite,
    },
    {
        'kicker': 'HERO 3 - MIDDLE EAST - 26 NOV 2026',
        'headline': 'HOUTHI STRIKE HITS SAUDI RAS TANURA REFINERY',
        'body': [
            'Houthis hit the Ras Tanura oil refinery and a',
            'tower in Riyadh, injuring 11. Saudi strikes in',
            'Yemen killed dozens, Houthis say. The Yemen',
            'ceasefire has collapsed. Gulf oil routes at risk.',
        ],
        'sure': 'HOW SURE: HIGH - VERIFIED 26 NOV',
        'scene': scene_tanker,
    },
]

GRID = [
    ('MACY\'S 100TH PARADE', 'New York, 26 Nov - a century of balloons', scene_parade),
    ('GAZA: HAMAS SECURITY CHIEF KILLED', 'Naeem Abu Nahel + 6 dead in Israeli strikes', scene_gaza),
    ('TRUMP READIES NEW TARIFFS', 'US shelves Russia business-deal peace plan', scene_containers),
    ('XI PROBES SHANGHAI STAR', 'Graft inquiry shakes China\'s power path', scene_shanghai),
    ('PAKISTAN\'S FIRST ASTRONAUT', 'Zeeshan Ali joins Shenzhou-24 to Tiangong', scene_rocket),
    ('INDIA: CONSTITUTION DAY', '18 years since the 26/11 Mumbai attacks', scene_temple),
    ('NEPAL PM IN INDIA', 'Rs 15,000 crore package; 5.6 quake in Koshi', scene_himalaya),
    ('BANGLADESH WAGE +36%', 'Garment workers win; Hasina eyes return', scene_factory),
    ('COLOMBIA: 20 HOSTAGES FREED', 'Police storm supermarket after 17 hours', scene_helicopter),
    ('N KOREA EXPELS SWISS', 'Pyongyang orders Swiss office closed', None),
    ('SARKOZY FACES TRIAL', 'Ex-president + Carla Bruni over witness case', scene_court),
    ('HERA SEES ASTEROID UP CLOSE', 'Images of Dimorphos, hit to test defences', None),
]

RAIL = [
    '16. CONGO - $965M MINING DEAL; MISSING CESSNA SOUGHT',
    '17. FLIPKART CEO TO STEP DOWN IN DECEMBER 2026',
    '18. SOORYAVANSHI, 15, SMASHES 204 OFF 53 BALLS',
    '19. GUKESH FACES SINDAROV IN WORLD CHESS FINAL',
    '20. EU COURT RULES ON CAGED ANIMALS; 3.7M JOBS AT RISK',
    '21. ISRAEL: IRAN DEVELOPING CHEMICAL WEAPONS',
    '22. FORT HOOD SURVIVORS LOSE FINAL APPEAL',
    '23. PLANE DOWN IN GULF OF MEXICO; SIX SOUGHT',
    '24. BRAZIL VIRUS CASES DOWN 68% VIA MOSQUITOES',
    '25. SOLOMON ISLANDS + AUSTRALIA SIGN SECURITY PACT',
    '26. 12,000 EVACUATED FROM UK CONCERT OVER GAS ALARM',
    '27. THANKSGIVING TRAVEL BUSIEST IN 16 YEARS',
    '28. VOYAGER 1 GOES SILENT BEFORE MILESTONE',
    '29. BITCOIN BELOW $60,000; GOLD FALLS; DOW 50,000',
    '30. HUAWEI GUILTY OF TRADE-SECRET THEFT IN US',
    '31. CROWDSTRIKE TO BUY ZSCALER FOR $44 BILLION',
    '32. THIRD MEASLES DEATH IN WISCONSIN; CASES PASS 900',
    '33. FIRST US BIRD-FLU DEATH LINKED TO DAIRY COWS',
    '34. 11 KILLED IN RAS AL KHAIMAH ROAD CRASH, UAE',
    '35. ESTONIA: RUSSIA WARNS OF "OPEN WAR" AT BORDER',
    '36. HANOI RESTAURANT BLAST KILLS AT LEAST SIX',
    '37. TAMIL NADU SIGNS $5.3 BILLION INVESTMENT DEALS',
]


def render():
    cv = Canvas(W, H, PAPER)
    # paper edge
    cv.rect(0, 0, W, 6, NAVY)
    cv.rect(0, H - 6, W, 6, NAVY)

    # masthead
    cv.text_center(10, 'THE WORLD', INK, 6)
    cv.text_center(52, 'THURSDAY 26 NOVEMBER 2026', RED, 2)
    cv.text_right(1008, 52, '37 STORIES - 9 REGIONS', NAVY, 2)
    cv.text(16, 52, 'NO. 330', GREY, 2)
    cv.hline(16, 86, 992, INK, 2)

    # date-check strip
    cv.rect(16, 94, 992, 20, NAVY)
    cv.text_center(98, 'DATE CHECK: THURSDAY 26 NOVEMBER 2026 - ALL 37 STORIES DATED AND VERIFIED', WHITE, 1)

    # world map
    draw_world_map(cv, 16, 120, 992, 74)

    # hero 1 (peak)
    hy, hh = 202, 216
    cv.rect(16, hy, 992, hh, WHITE)
    cv.rect(16, hy, 992, hh, INK)
    cv.rect(17, hy + 1, 990, hh - 2, WHITE)
    h = HEROES[0]
    h['scene'](cv, 24, hy + 8, 300, hh - 16)
    tx = 340
    cv.text(tx, hy + 10, h['kicker'], RED, 1)
    lines = wrap_text(h['headline'], 992 - tx - 16, 3)
    yy = hy + 26
    for ln in lines:
        cv.text(tx, yy, ln, INK, 3)
        yy += 24
    yy += 4
    for b in h['body']:
        cv.text(tx, yy, b, INK, 2)
        yy += 15
    yy += 6
    cv.rect(tx, yy, text_width(h['sure'], 1) + 8, 16, GOLD)
    cv.text(tx + 4, yy + 4, h['sure'], INK, 1)

    # wing heroes
    wy, wh = 426, 186
    for i, h in enumerate(HEROES[1:]):
        x0 = 16 + i * 500
        cv.rect(x0, wy, 492, wh, WHITE)
        cv.rect(x0, wy, 492, wh, INK)
        cv.rect(x0 + 1, wy + 1, 490, wh - 2, WHITE)
        h['scene'](cv, x0 + 8, wy + 8, 150, wh - 16)
        tx = x0 + 166
        cv.text(tx, wy + 10, h['kicker'], RED, 1)
        lines = wrap_text(h['headline'], 492 - 166 - 12, 2)
        yy = wy + 24
        for ln in lines:
            cv.text(tx, yy, ln, INK, 2)
            yy += 17
        yy += 2
        for b in h['body']:
            cv.text(tx, yy, b, INK, 1)
            yy += 9
        yy += 4
        cv.text(tx, yy, h['sure'], NAVY, 1)

    # grid: 12 cards, 4 cols x 3 rows
    gy, gh = 620, 204
    cw, chh = 242, 64
    for idx, (title, sub, scene) in enumerate(GRID):
        r, c = divmod(idx, 4)
        x0 = 16 + c * (cw + 8)
        y0 = gy + r * (chh + 6)
        cv.rect(x0, y0, cw, chh, WHITE)
        cv.hline(x0, y0, cw, INK)
        cv.hline(x0, y0 + chh - 1, cw, INK)
        cv.vline(x0, y0, chh, INK)
        cv.vline(x0 + cw - 1, y0, chh, INK)
        if scene is not None:
            scene(cv, x0 + 4, y0 + 4, 46, chh - 8)
        else:
            # small motif: flag bars for N Korea, rock for asteroid
            if idx == 9:
                cv.rect(x0 + 4, y0 + 4, 46, chh - 8, NAVY)
                cv.rect(x0 + 4, y0 + 4, 46, 10, RED)
                cv.circle(x0 + 27, y0 + 30, 8, WHITE)
            else:
                cv.rect(x0 + 4, y0 + 4, 46, chh - 8, (40, 40, 52))
                cv.circle(x0 + 27, y0 + 30, 14, (120, 118, 110))
                cv.circle(x0 + 20, y0 + 26, 3, (80, 78, 72))
                cv.circle(x0 + 32, y0 + 34, 2, (80, 78, 72))
        tx = x0 + 56
        tlines = wrap_text(title, cw - 56 - 6, 1)
        yy = y0 + 5
        for ln in tlines[:2]:
            cv.text(tx, yy, ln, INK, 1)
            yy += 9
        slines = wrap_text(sub, cw - 56 - 6, 1)
        for ln in slines[:2]:
            cv.text(tx, yy, ln, GREY, 1)
            yy += 9
        cv.text(tx, y0 + chh - 12, '26 NOV - VERIFIED', NAVY, 1)

    # rail: 22 items, 2 cols x 11 rows
    ry = 836
    for idx, item in enumerate(RAIL):
        col, row = divmod(idx, 11)
        x0 = 16 + col * 500
        y0 = ry + row * 15
        cv.text(x0, y0, item, INK, 1)

    # footer
    cv.hline(16, 1006, 992, INK, 2)
    cv.text_center(1012, 'CHECKED 26 NOVEMBER 2026 - THE WORLD - 37 STORIES - 9 REGIONS - SOURCES: NEWS SERVICES', GREY, 1)

    add_grain(cv, density=0.085, seed=20261126)
    return cv


def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(out_dir, 'entry.png')
    cv = render()
    n = save_png(cv, out)
    print('wrote', out, n, 'bytes')


if __name__ == '__main__':
    main()
