# THE WORLD IN ONE DAY — Sunday 29 November 2026
# make.fun news-image-20261129 — built from scratch, stdlib-only Python.
# Draws a light newsprint front page: masthead, numbers strip, UTC timeline,
# 3 illustrated leads, 10 illustrated cards, pinned world map, DATE CHECK box,
# 24-item digest. 37 stories, every one dated 29 November 2026 (happened or
# first reported that day); near-miss 28 Nov items are named in DATE CHECK.
# Deterministic: no network, no time, no randomness. Writes /output/entry.png.

import os
import struct
import zlib

# ---------------------------------------------------------------- font: 5x7
# Hand-drawn bitmap font, caps + digits + punctuation. '#' = ink, '.' = empty.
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
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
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
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ',': (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ':': (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ';': (".....", "..#..", ".....", ".....", ".....", "..#..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '%': ("#...#", "#..#.", "....#", "...#.", "..#..", ".#..#", "#...#"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '&': (".###.", "#...#", "#...#", ".#.#.", "#.#..", "#..#.", ".##.#"),
    '+': (".....", ".....", "..#..", ".###.", "..#..", ".....", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    'o': (".###.", "#...#", "#...#", ".###.", ".....", ".....", "....."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
}

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (166, 25, 46)
BLUE = (31, 78, 121)
GREY = (110, 108, 100)
TAN = (214, 196, 160)
GREEN = (96, 128, 84)
SAND = (232, 222, 196)
SKY = (214, 230, 238)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c, t=1):
        for xx in range(min(x0, x1), max(x0, x1) + 1):
            for k in range(t):
                self.set(xx, y + k, c)

    def vline(self, x, y0, y1, c, t=1):
        for yy in range(min(y0, y1), max(y0, y1) + 1):
            for k in range(t):
                self.set(x + k, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def poly(self, pts, c, fill=True):
        if not fill:
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                self.line(a[0], a[1], b[0], b[1], c)
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(xs[i], xs[i + 1] + 1):
                    self.set(x, y, c)

    # ---- text ----
    def glyph(self, x, y, ch, s, c):
        g = FONT.get(ch)
        if g is None:
            return
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '#':
                    self.rect(x + col * s, y + r * s, s, s, c)

    def text(self, x, y, s, c, t):
        for ch in t:
            self.glyph(x, y, ch, s, c)
            x += 6 * s
        return x

    def text_w(self, s, t):
        return len(t) * 6 * s - s

    def text_c(self, cx, y, s, c, t):
        self.text(cx - self.text_w(s, t) // 2, y, s, c, t)

    def wrap(self, s, t, maxw):
        """Greedy wrap into lines fitting maxw pixels at scale s."""
        words = t.split(' ')
        lines, cur = [], ''
        for w in words:
            trial = (cur + ' ' + w).strip()
            if self.text_w(s, trial) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines


def _chunk(typ, data):
    c = struct.pack('>I', len(data)) + typ + data
    return c + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)


def write_png(cv, path):
    raw = b''.join(b'\x00' + bytes(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
                   for y in range(cv.h))
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', ihdr)
    png += _chunk(b'IDAT', zlib.compress(raw, 9))
    png += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- illustrations
# Every picture is drawn from rectangles, lines and circles: original art,
# no photographs, no flags with emblems, nothing copied from elsewhere.

def illo_spain(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y, w, 14, (196, 30, 44))          # flag band: red
    cv.rect(x, y + 14, w, 14, (255, 201, 60))    # yellow
    cv.rect(x, y + 28, w, 14, (196, 30, 44))    # red
    bx, by = x + w // 2 - 52, y + 52
    cv.rect(bx, by, 104, 62, TAN)                # ballot box
    cv.frame(bx, by, 104, 62, INK, 2)
    cv.rect(bx + 30, by - 4, 44, 8, INK)         # slot
    cv.rect(bx + 26, by - 34, 52, 32, PAPER)     # ballot paper
    cv.frame(bx + 26, by - 34, 52, 32, INK, 2)
    cv.line(bx + 32, by - 18, bx + 42, by - 8, RED)
    cv.line(bx + 42, by - 8, bx + 66, by - 28, RED)
    cv.text_c(x + w // 2, y + h - 18, 2, INK, "29N")


def illo_netanyahu(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    cv.rect(x, y, w, 10, BLUE)                   # blue stripe
    cv.rect(x, y + h - 10, w, 10, BLUE)          # blue stripe
    # two figures at a table, facing each other
    for cx, col in ((x + w // 2 - 58, (60, 60, 60)), (x + w // 2 + 58, (90, 90, 90))):
        cv.circle(cx, y + 46, 13, col, fill=True)
        cv.poly([(cx - 20, y + 108), (cx + 20, y + 108),
                 (cx + 12, y + 62), (cx - 12, y + 62)], col, fill=True)
    cv.rect(x + 20, y + 100, w - 40, 8, (120, 90, 60))   # table
    cv.line(x + w // 2 - 38, y + 84, x + w // 2 + 38, y + 84, RED)  # handshake
    cv.line(x + w // 2 - 38, y + 84, x + w // 2 - 28, y + 76, RED)
    cv.line(x + w // 2 + 38, y + 84, x + w // 2 + 28, y + 76, RED)
    cv.text_c(x + w // 2, y + h - 16, 1, GREY, "ROTATION TALKS")


def illo_saudi(cv, x, y, w, h):
    cv.rect(x, y, w, h, (24, 40, 66))           # night sky
    for sx, sy in ((x + 30, y + 18), (x + 90, y + 30), (x + 200, y + 14),
                   (x + 260, y + 34), (x + 150, y + 22)):
        cv.rect(sx, sy, 2, 2, PAPER)
    # radar dome arcs (kept inside the box: centre up, radii small)
    cx, cy = x + w // 2, y + 62
    for r in (18, 30, 42):
        cv.circle(cx, cy, r, (120, 180, 210))
    # incoming missiles, intercepted
    for mx, my, dx, dy in ((x + 40, y + 30, 1, 1), (x + w - 50, y + 24, -1, 1),
                           (x + w // 2 + 90, y + 18, 0, 1)):
        cv.line(mx, my, mx + dx * 26, my + dy * 26, (255, 201, 60))
        cv.rect(mx + dx * 26 - 2, my + dy * 26 - 2, 5, 5, RED)
    # burst
    bx, by = x + w // 2, y + 44
    for a in range(8):
        dx = (1 if a % 2 == 0 else -1) * (8 + (a * 3) % 14)
        dy = (1 if a < 4 else -1) * (6 + (a * 5) % 12)
        cv.line(bx, by, bx + dx, by + dy, (255, 201, 60))
    cv.circle(bx, by, 5, (255, 201, 60), fill=True)
    cv.text_c(x + w // 2, y + h - 16, 1, PAPER, "INTERCEPTED OVER RIYADH")


def illo_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cv.circle(x + w - 34, y + 22, 14, (255, 201, 60), fill=True)  # sun
    base = y + h - 12
    for bx, bw, bh in ((x + 8, 34, 58), (x + 48, 28, 76), (x + 82, 36, 50),
                       (x + 124, 30, 84), (x + 160, 28, 62)):
        cv.rect(bx, base - bh, bw, bh, (150, 140, 120))
        cv.frame(bx, base - bh, bw, bh, INK, 1)
        cv.rect(bx + 6, base - bh + 8, 6, 6, INK)
        cv.rect(bx + bw - 14, base - bh + 8, 6, 6, INK)
    cv.line(x + 52, y + 30, x + 66, y + 52, GREY)   # smoke
    cv.line(x + 60, y + 28, x + 74, y + 50, GREY)
    cv.text_c(x + w // 2, y + h - 14, 1, INK, "GAZA CITY")


def illo_ukraine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (200, 214, 228))
    cv.rect(x, y, w, h // 2, (70, 130, 200))       # sky blue
    cv.rect(x, y + h // 2, w, h // 2, (255, 210, 60))  # wheat yellow
    cx, cy = x + w // 2, y + 34
    cv.rect(cx - 26, cy - 4, 52, 8, INK)           # drone body
    for rx in (cx - 30, cx + 30):
        cv.rect(rx - 12, cy - 12, 24, 3, INK)     # rotors
    cv.rect(cx - 3, cy + 4, 6, 10, INK)
    # shield
    sx, sy = x + w // 2, y + h - 46
    cv.poly([(sx - 26, sy), (sx + 26, sy), (sx + 26, sy + 22),
             (sx, sy + 40), (sx - 26, sy + 22)], (255, 255, 255), fill=True)
    cv.poly([(sx - 26, sy), (sx + 26, sy), (sx + 26, sy + 22),
             (sx, sy + 40), (sx - 26, sy + 22)], INK, fill=False)
    cv.text_c(sx, sy + 10, 2, RED, "7")


def illo_yemen(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 30, y + 20, 12, (255, 201, 60), fill=True)
    hx, hy = x + 18, y + h - 52
    cv.poly([(hx, hy), (hx + 150, hy), (hx + 138, hy + 22),
             (hx + 12, hy + 22)], (90, 60, 40), fill=True)
    for cx, col in ((hx + 22, RED), (hx + 62, BLUE), (hx + 102, GREEN)):
        cv.rect(cx, hy - 22, 34, 22, col)
        cv.frame(cx, hy - 22, 34, 22, INK, 1)
    cv.rect(hx + 140, hy - 40, 4, 40, INK)         # mast
    for wy in (y + h - 26, y + h - 14):
        for wx in range(x + 6, x + w - 6, 24):
            cv.line(wx, wy, wx + 12, wy - 4, BLUE)
            cv.line(wx + 12, wy - 4, wx + 24, wy, BLUE)
    cv.text_c(x + w // 2, y + 8, 1, INK, "GULF OF ADEN")


def illo_ecuador(cv, x, y, w, h):
    cv.rect(x, y, w, h, (170, 190, 205))
    for rx in range(x + 10, x + w - 10, 18):       # rain
        cv.line(rx, y + 8, rx - 6, y + 26, BLUE)
    hx, hy = x + w // 2 - 40, y + h - 58
    cv.poly([(hx - 8, hy + 22), (hx + 88, hy + 22), (hx + 40, hy - 12)], RED, fill=True)
    cv.rect(hx, hy + 22, 80, 30, TAN)
    cv.frame(hx, hy + 22, 80, 30, INK, 2)
    cv.rect(hx + 32, hy + 30, 16, 22, INK)
    for wy in (y + h - 20, y + h - 10):
        for wx in range(x + 6, x + w - 6, 22):
            cv.line(wx, wy, wx + 11, wy - 4, BLUE)
            cv.line(wx + 11, wy - 4, wx + 22, wy, BLUE)
    cv.text_c(x + w // 2, y + h - 30, 1, INK, "34 DEAD SINCE AUGUST")


def illo_blackfriday(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    bx, by = x + w // 2 - 34, y + 14
    cv.poly([(bx, by + 14), (bx + 68, by + 14), (bx + 60, by + 66),
             (bx + 8, by + 66)], RED, fill=True)
    cv.line(bx + 20, by + 14, bx + 20, by - 2, INK)
    cv.line(bx + 48, by + 14, bx + 48, by - 2, INK)
    cv.line(bx + 20, by - 2, bx + 48, by - 2, INK)
    cv.text_c(x + w // 2, by + 30, 3, PAPER, "%")
    cv.text_c(x + w // 2, y + h - 16, 1, INK, "TECH LEADS SALES")


def illo_crypto(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    cx, cy = x + w // 2 - 20, y + 34
    cv.circle(cx, cy, 26, (255, 201, 60), fill=True)
    cv.circle(cx, cy, 26, INK)
    cv.circle(cx, cy, 20, (230, 170, 40))
    cv.text_c(cx, cy - 10, 2, INK, "WL")
    ax, ay = x + w - 44, y + 12
    cv.line(ax, ay, ax, ay + 52, RED)
    cv.line(ax, ay + 52, ax - 12, ay + 38, RED)
    cv.line(ax, ay + 52, ax + 12, ay + 38, RED)
    cv.text_c(x + w // 2, y + h - 16, 1, RED, "DOWN OVER 50 PCT")


def illo_ai(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 34, 44))
    cx, cy = x + w // 2, y + h // 2 - 4
    cv.rect(cx - 30, cy - 30, 60, 60, (60, 90, 120))
    cv.frame(cx - 30, cy - 30, 60, 60, PAPER, 2)
    cv.rect(cx - 14, cy - 14, 28, 28, PAPER)
    for px in (cx - 30, cx + 30):
        for py in (cy - 20, cy, cy + 20):
            cv.line(px - 10 if px < cx else px, py, px - 2 if px < cx else px + 2, py, PAPER)
    for py in (cy - 30, cy + 30):
        for px in (cx - 20, cx, cx + 20):
            cv.line(px, py - 10 if py < cy else py, px, py - 2 if py < cy else py + 2, PAPER)
    cv.circle(cx - 44, cy - 26, 4, (255, 201, 60), fill=True)
    cv.circle(cx + 44, cy + 22, 4, (255, 201, 60), fill=True)
    cv.text_c(x + w // 2, y + h - 14, 1, PAPER, "MATHS AT STAKE")


def illo_india(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cx = x + w // 2
    base = y + h - 12
    cv.rect(cx - 70, base - 34, 140, 34, (200, 170, 120))
    cv.frame(cx - 70, base - 34, 140, 34, INK, 2)
    cv.poly([(cx - 26, base - 34), (cx + 26, base - 34), (cx, base - 62)], RED, fill=True)
    cv.circle(cx, base - 62, 5, RED, fill=True)
    for px in range(cx - 60, cx + 61, 20):
        cv.rect(px, base - 28, 6, 28, INK)
    cv.rect(x, y, w, 8, (255, 153, 51))
    cv.rect(x, y + 8, w, 8, PAPER)
    cv.rect(x, y + 16, w, 8, (19, 136, 8))
    cv.text_c(cx, y + h - 28, 1, INK, "97 SEATS MOVE")


def illo_chess(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    bs = 18
    ox, oy = x + w // 2 - 2 * bs, y + 10
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                cv.rect(ox + c * bs, oy + r * bs, bs, bs, INK)
            else:
                cv.rect(ox + c * bs, oy + r * bs, bs, bs, PAPER)
    cv.frame(ox, oy, 4 * bs, 4 * bs, INK, 2)
    kx, ky = ox + bs, oy + bs
    cv.rect(kx + 4, ky + 10, 10, 8, RED)
    cv.poly([(kx + 4, ky + 10), (kx + 14, ky + 10), (kx + 14, ky + 2),
             (kx + 10, ky + 6), (kx + 6, ky + 2)], RED, fill=True)
    cv.text_c(x + w // 2, y + h - 16, 2, INK, "2-2")


def illo_migrants(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + 28, y + 18, 11, (255, 201, 60), fill=True)
    bx, by = x + w // 2 - 52, y + 40
    cv.poly([(bx, by), (bx + 104, by), (bx + 92, by + 20),
             (bx + 12, by + 20)], (120, 70, 40), fill=True)
    cv.rect(bx + 44, by - 22, 4, 22, INK)
    cv.poly([(bx + 48, by - 22), (bx + 78, by - 12), (bx + 48, by - 4)], RED, fill=True)
    for wy in (y + h - 26, y + h - 14):
        for wx in range(x + 6, x + w - 6, 22):
            cv.line(wx, wy, wx + 11, wy - 4, BLUE)
            cv.line(wx + 11, wy - 4, wx + 22, wy, BLUE)
    lx, ly = x + w - 34, y + h - 34
    cv.circle(lx, ly, 11, RED)
    cv.circle(lx, ly, 6, SKY)
    cv.text_c(x + w // 2, y + 6, 1, INK, "GREEK ISLANDS")

# ---------------------------------------------------------------- world map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-65, 45), (-75, 35), (-80, 25),
     (-90, 20), (-97, 16), (-105, 20), (-117, 32), (-125, 40), (-125, 48),
     (-140, 60), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -38), (-65, -45), (-70, -55), (-73, -40), (-70, -20),
     (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68),
     (45, 60), (40, 50), (35, 45), (30, 45), (28, 41), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 43), (-2, 37)],
    [(-6, 35), (0, 36), (10, 37), (20, 32), (30, 31), (32, 31), (35, 28),
     (40, 20), (43, 12), (48, 11), (51, 10), (46, 0), (40, -10), (35, -18),
     (32, -26), (28, -33), (20, -35), (15, -28), (12, -18), (9, -1),
     (9, 4), (-8, 5), (-13, 8), (-17, 15), (-16, 20), (-15, 27), (-10, 31)],
    [(32, 36), (36, 36), (42, 41), (45, 40), (48, 38), (52, 37), (55, 27),
     (58, 25), (60, 25), (62, 25), (66, 25), (70, 20), (72, 20), (76, 10),
     (80, 7), (85, 18), (88, 22), (91, 22), (94, 17), (98, 10), (100, 8),
     (103, 2), (105, 9), (108, 12), (110, 20), (114, 22), (118, 25),
     (120, 28), (122, 32), (127, 35), (130, 38), (132, 42), (135, 44),
     (140, 45), (142, 50), (140, 55), (142, 60), (158, 62), (162, 66),
     (170, 66), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52),
     (150, 45), (142, 42), (140, 38), (135, 35), (130, 32), (127, 30),
     (122, 28), (118, 24), (110, 20), (105, 15), (100, 10), (95, 15),
     (92, 20), (88, 22), (85, 20), (80, 15), (76, 10), (72, 20), (68, 23),
     (62, 25), (58, 26), (55, 27), (52, 28), (50, 30), (48, 30), (45, 32),
     (42, 36), (38, 36), (35, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
]

PINS = [  # (number, label, lon, lat, dx, dy) — dx/dy nudge crowded pins apart
    (1, "SPAIN", -3, 40, 0, 0), (2, "ISRAEL", 35, 31, 0, 0),
    (3, "SAUDI", 45, 24, 0, 0), (4, "ECUADOR", -78, -1, 0, 0),
    (5, "INDIA", 78, 21, 0, 0), (6, "USA", -98, 38, 0, 0),
    (7, "GREECE", 24, 38, 0, 0), (8, "YEMEN", 45, 15, 12, 9),
]


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (208, 226, 232))
    cv.frame(x, y, w, h, INK, 2)
    def px(lon, lat):
        return (x + 6 + int((lon + 170) / 360.0 * (w - 12)),
                y + 4 + int((75 - lat) / 130.0 * (h - 22)))
    for cont in CONTINENTS:
        cv.poly([px(lon, lat) for lon, lat in cont], TAN, fill=True)
        cv.poly([px(lon, lat) for lon, lat in cont], INK, fill=False)
    for n, label, lon, lat, dx, dy in PINS:
        cx, cy = px(lon, lat)
        cx, cy = cx + dx, cy + dy
        cv.circle(cx, cy, 6, RED, fill=True)
        cv.circle(cx, cy, 6, PAPER)
        cv.text(cx - 3, cy - 3, 1, PAPER, str(n))
    cv.text(x + 8, y + h - 24, 1, INK,
            "1 SPAIN  2 ISRAEL  3 SAUDI  4 ECUADOR  5 INDIA")
    cv.text(x + 8, y + h - 15, 1, INK, "6 USA  7 GREECE  8 YEMEN")

# ---------------------------------------------------------------- card icons (48px strip)
def icon_overdose(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    base = y + h - 8
    for i, bh in enumerate((34, 26, 18)):
        bx = x + 24 + i * 34
        cv.rect(bx, base - bh, 22, bh, RED)
        cv.frame(bx, base - bh, 22, bh, INK, 1)
    cv.text(x + 132, y + 12, 2, INK, "6-YR")
    cv.text(x + 132, y + 28, 1, GREY, "LOW")


def icon_kennedy(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cx = x + w // 2
    base = y + h - 6
    cv.poly([(cx - 52, base - 20), (cx + 52, base - 20), (cx, base - 38)], (200, 170, 120), fill=True)
    cv.rect(cx - 52, base - 20, 104, 20, (200, 170, 120))
    cv.frame(cx - 52, base - 20, 104, 20, INK, 1)
    for px in range(cx - 44, cx + 45, 18):
        cv.rect(px, base - 16, 5, 16, INK)
    cv.poly([(x + w - 70, y + 4), (x + w - 6, y + 4), (x + w - 30, y + 22),
             (x + w - 70, y + 22)], PAPER, fill=True)
    cv.line(x + w - 70, y + 4, x + w - 30, y + 22, INK)
    cv.line(x + w - 6, y + 4, x + w - 30, y + 22, INK)


def icon_prison(cv, x, y, w, h):
    cv.rect(x, y, w, h, (60, 60, 66))
    for bx in range(x + 14, x + w - 14, 18):
        if x + 86 <= bx <= x + 104:
            continue  # open door gap
        cv.vline(bx, y + 4, y + h - 16, PAPER, 3)
    cv.circle(x + w // 2, y + 12, 6, (255, 201, 60), fill=True)
    cv.text(x + w // 2 - 30, y + h - 12, 1, PAPER, "FREE AT LAST")


def icon_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cv.circle(x + w - 18, y + 10, 7, (255, 201, 60), fill=True)
    base = y + h - 4
    for bx, bw, bh in ((x + 8, 26, 24), (x + 40, 22, 32), (x + 68, 28, 20),
                       (x + 102, 24, 36), (x + 132, 24, 26), (x + 162, 24, 30)):
        cv.rect(bx, base - bh, bw, bh, (150, 140, 120))
        cv.frame(bx, base - bh, bw, bh, INK, 1)


def icon_ukraine(cv, x, y, w, h):
    cv.rect(x, y, w, h // 2, (70, 130, 200))
    cv.rect(x, y + h // 2, w, h // 2, (255, 210, 60))
    cx, cy = x + w // 2, y + 14
    cv.rect(cx - 20, cy - 3, 40, 6, INK)
    for rx in (cx - 23, cx + 23):
        cv.rect(rx - 10, cy - 9, 20, 2, INK)
    cv.rect(cx - 2, cy + 3, 5, 8, INK)
    sx, sy = x + w // 2, y + h - 22
    cv.poly([(sx - 13, sy), (sx + 13, sy), (sx + 13, sy + 11),
             (sx, sy + 20), (sx - 13, sy + 11)], (255, 255, 255), fill=True)
    cv.poly([(sx - 13, sy), (sx + 13, sy), (sx + 13, sy + 11),
             (sx, sy + 20), (sx - 13, sy + 11)], INK, fill=False)
    cv.text_c(sx, sy + 4, 1, RED, "7")


def icon_yemen(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    hx, hy = x + 24, y + h - 24
    cv.poly([(hx, hy), (hx + 130, hy), (hx + 120, hy + 12),
             (hx + 10, hy + 12)], (90, 60, 40), fill=True)
    for cx, col in ((hx + 16, RED), (hx + 52, BLUE), (hx + 88, GREEN)):
        cv.rect(cx, hy - 12, 28, 12, col)
        cv.frame(cx, hy - 12, 28, 12, INK, 1)
    for wx in range(x + 6, x + w - 6, 20):
        cv.line(wx, y + h - 6, wx + 10, y + h - 10, BLUE)
        cv.line(wx + 10, y + h - 10, wx + 20, y + h - 6, BLUE)


def icon_ecuador(cv, x, y, w, h):
    cv.rect(x, y, w, h, (170, 190, 205))
    for rx in range(x + 10, x + w - 10, 16):
        cv.line(rx, y + 4, rx - 5, y + 16, BLUE)
    hx, hy = x + w // 2 - 30, y + h - 26
    cv.poly([(hx - 6, hy + 12), (hx + 66, hy + 12), (hx + 30, hy - 6)], RED, fill=True)
    cv.rect(hx, hy + 12, 60, 14, TAN)
    cv.frame(hx, hy + 12, 60, 14, INK, 1)
    for wx in range(x + 6, x + w - 6, 20):
        cv.line(wx, y + h - 5, wx + 10, y + h - 9, BLUE)
        cv.line(wx + 10, y + h - 9, wx + 20, y + h - 5, BLUE)


def icon_blackfriday(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    bx, by = x + w // 2 - 18, y + 8
    cv.poly([(bx, by + 8), (bx + 36, by + 8), (bx + 32, by + 32),
             (bx + 4, by + 32)], RED, fill=True)
    cv.line(bx + 10, by + 8, bx + 10, by - 1, INK)
    cv.line(bx + 26, by + 8, bx + 26, by - 1, INK)
    cv.line(bx + 10, by - 1, bx + 26, by - 1, INK)
    cv.text_c(x + w // 2, by + 15, 2, PAPER, "%")


def icon_crypto(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    cx, cy = x + w // 2 - 24, y + h // 2
    cv.circle(cx, cy, 15, (255, 201, 60), fill=True)
    cv.circle(cx, cy, 15, INK)
    cv.text_c(cx, cy - 6, 1, INK, "WL")
    ax, ay = x + w - 30, y + 6
    cv.line(ax, ay, ax, ay + 30, RED)
    cv.line(ax, ay + 30, ax - 8, ay + 21, RED)
    cv.line(ax, ay + 30, ax + 8, ay + 21, RED)


def icon_ai(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 34, 44))
    cx, cy = x + w // 2, y + h // 2
    cv.rect(cx - 16, cy - 16, 32, 32, (60, 90, 120))
    cv.frame(cx - 16, cy - 16, 32, 32, PAPER, 2)
    cv.rect(cx - 7, cy - 7, 14, 14, PAPER)
    for px in (cx - 16, cx + 16):
        for py in (cy - 8, cy + 8):
            cv.line(px - 6 if px < cx else px, py, px - 1 if px < cx else px + 1, py, PAPER)


def icon_india(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cx = x + w // 2
    base = y + h - 4
    cv.rect(cx - 52, base - 18, 104, 18, (200, 170, 120))
    cv.frame(cx - 52, base - 18, 104, 18, INK, 1)
    cv.poly([(cx - 16, base - 18), (cx + 16, base - 18), (cx, base - 34)], RED, fill=True)
    for px in range(cx - 44, cx + 45, 15):
        cv.rect(px, base - 14, 4, 14, INK)
    cv.rect(x, y, w, 4, (255, 153, 51))
    cv.rect(x, y + 4, w, 4, PAPER)
    cv.rect(x, y + 8, w, 4, (19, 136, 8))


def icon_chess(cv, x, y, w, h):
    cv.rect(x, y, w, h, PAPER)
    bs = 9
    ox, oy = x + 12, y + 5
    for r in range(4):
        for c in range(4):
            col = INK if (r + c) % 2 == 0 else PAPER
            cv.rect(ox + c * bs, oy + r * bs, bs, bs, col)
    cv.frame(ox, oy, 4 * bs, 4 * bs, INK, 1)
    cv.text(x + 70, y + 14, 2, INK, "2-2")


def icon_migrants(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    bx, by = x + w // 2 - 40, y + 16
    cv.poly([(bx, by), (bx + 80, by), (bx + 72, by + 12),
             (bx + 8, by + 12)], (120, 70, 40), fill=True)
    cv.rect(bx + 34, by - 14, 3, 14, INK)
    cv.poly([(bx + 37, by - 14), (bx + 58, by - 7), (bx + 37, by - 2)], RED, fill=True)
    for wx in range(x + 6, x + w - 6, 20):
        cv.line(wx, y + h - 6, wx + 10, y + h - 10, BLUE)
        cv.line(wx + 10, y + h - 10, wx + 20, y + h - 6, BLUE)
    lx, ly = x + w - 22, y + h - 16
    cv.circle(lx, ly, 8, RED)
    cv.circle(lx, ly, 4, SKY)

# ---------------------------------------------------------------- story data
LEADS = [
    ("EUROPE - ELECTION DAY", "SPAIN VOTES IN SNAP ELECTION",
     "38.6M VOTERS CHOOSE 350 SEATS. PP LEADS FINAL POLLS BUT NEEDS VOX FOR 176.",
     "FORECAST", illo_spain),
    ("ISRAEL - UNITY TALKS", "NETANYAHU OFFERS RIVAL THE TOP JOB",
     "PM SAYS EISENKOT CAN SERVE FIRST IN ROTATION DEAL. TALKS STALL OVER TERMS.",
     "REPORTED", illo_netanyahu),
    ("MIDDLE EAST - RED SEA WAR", "SAUDI DEFENCES STOP SUNDAY STRIKES",
     "HOUTHI DRONES AND MISSILES INTERCEPTED OVER RIYADH AND THE SOUTH. ALERTS IN 3 CITIES.",
     "REPORTED", illo_saudi),
]

CARDS = [
    ("S AMERICA - CONFIRMED", "EL NINO FLOODS HIT PERU AND ECUADOR", icon_ecuador),
    ("USA - REPORTED", "US OVERDOSE DEATHS AT 6-YEAR LOW", icon_overdose),
    ("USA - REPORTED", "STORM BLOWS TARP OFF KENNEDY CENTER", icon_kennedy),
    ("SYRIA - REPORTED", "FREED FROM SYRIAN PRISON, STILL TRAPPED", icon_prison),
    ("USA - REPORTED", "SHOPPERS SPEND BIG ON TECH", icon_blackfriday),
    ("CRYPTO - REPORTED", "TRUMP TOKEN FALLS OVER 50 PCT", icon_crypto),
    ("TECH - REPORTED", "AI LABS SIT ON BOMBSHELL, EXPERTS SAY", icon_ai),
    ("INDIA - REPORTED", "DELIMITATION BILL RESHAPES 97 SEATS", icon_india),
    ("CHESS - REPORTED", "GUKESH-SINDAROV DRAWN, 2-2", icon_chess),
    ("EUROPE - REPORTED", "TWO DIE AS MIGRANTS REACH GREECE", icon_migrants),
]

DIGEST = [
    "METS EXTEND BENGE, 8 YEARS, $130M - ESPN",
    "BLUE JAYS SIGN MOREJON, 5 YEARS, $115M - ESPN",
    "PATRIOTS WR BROWN PLACED ON IR - ESPN",
    "UNC ROUTS NC STATE, BOWL-ELIGIBLE - ESPN",
    "COLORADO WINS BIG; SANDERS FUTURE ASKED - FOX",
    "WWE HONOURS BRONSON REED BEFORE SURVIVOR SERIES - FOX",
    "FORT HOOD ATTACKER FIGHTS TEXAS TRANSFER - FOX",
    "GTA WEST BANK EDITION SHOWS LIFE IN PALESTINE - AL JAZEERA",
    "WORDLE 1989 HINTS AND ANSWER - CNET",
    "AI UPENDED MATH. IS PHYSICS NEXT? - NYT",
    "TECH LEADERS WANTED HUANG BACK, CALLED VANCE - WAPO",
    "RACE FOR CONTROL OF NASA JET LAB - LA TIMES",
    "THANKSGIVING TRAVELLERS PACK AIRPORTS - NYT",
    "THOUSANDS STILL WITHOUT POWER AFTER STORM - NYT",
    "J AND K NOTIFIES NATIONAL LAW UNIVERSITY - THE HINDU",
    "COURT CLEARS WAY FOR HOCKEY INDIA POLLS - 29 NOV",
    "RAILWAYS OPENS AYODHYA-JANAKPUR BOOKINGS - 29 NOV",
    "CENTRE CLEARS RS 11,000 CR MAKING SCHEME - 29 NOV",
    "DENMARK EYES DEFENCE TIES WITH INDIA - TOI",
    "NATHAN LYON DROPPED FROM AUSTRALIA SIDE - 29 NOV",
    "VAZIRALLI WINS FIRST PSA SQUASH TITLE - 29 NOV",
    "QUEEN CAMILLA: NO PRESENT LIKE A BOOK - BBC",
    "MAN HELD OVER MURDER OF GIRL, 16 - BBC",
    "IRAN CLAIMS IT DOWNED DRONE OVER HORMUZ - CLAIM",
]

EXCLUDED = [
    "LA QUAKE M5.0 - SAT 28 NOV",
    "MYANMAR WEDDING STRIKE - SAT 28 NOV",
    "AFGHAN SCHOOL BLAST - SAT 28 NOV",
    "DAVIS CUP SEMI, SPAIN 2-0 GB - SAT 28 NOV",
    "MACYS 100TH PARADE - SAT 28 NOV",
    "TAIWAN LOCAL ELECTIONS - SAT 28 NOV",
    "UK NET MIGRATION 77,000 - THU 26 NOV",
    "ITLOS SEA LION RULING - SAT 28 NOV",
    "GAZA: AL-HAYYA STRIKE - FRI 27 NOV",
    "YEMEN HIJACK, MARSA VIRGO - SAT 28 NOV",
    "UKRAINE DRONE TOLL, 10 DEAD - SAT 28 NOV",
]

NUMBERS = [
    ("38.6M", "SPANISH VOTERS"), ("350", "SEATS IN PLAY"),
    ("176", "TO GOVERN"), ("34", "DEAD, ECUADOR FLOODS"),
    ("$59,213", "BITCOIN, 29 NOV"), ("$130M", "METS SIGN BENGE"),
]

TIMELINE = [
    ("00:40", "NETANYAHU OFFERS EISENKOT FIRST PM TURN"),
    ("08:00", "SPAIN POLLS OPEN"),
    ("19:00", "SPAIN POLLS CLOSE, EXIT POLLS"),
    ("20:00", "RESULTS DUE"),
]

# ---------------------------------------------------------------- layout
def tag(cv, x, y, t, fg=PAPER, bg=RED):
    w = cv.text_w(1, t) + 10
    cv.rect(x, y, w, 12, bg)
    cv.text(x + 5, y + 2, 1, fg, t)
    return w


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.hline(8, 1015, 6, INK, 2)
    cv.text_c(512, 12, 5, INK, "THE WORLD IN ONE DAY")
    cv.text_c(512, 54, 2, RED, "SUNDAY 29 NOVEMBER 2026")
    cv.text(16, 56, 1, GREY, "NO. 333")
    cv.text(1016 - cv.text_w(1, "ONE DAY - THE WHOLE WORLD"), 56, 1, GREY,
            "ONE DAY - THE WHOLE WORLD")
    cv.hline(8, 1015, 74, INK, 2)
    # numbers strip
    cw = (1024 - 16) // 6
    for i, (v, lab) in enumerate(NUMBERS):
        x = 8 + i * cw
        cv.text_c(x + cw // 2, 80, 2, INK, v)
        cv.text_c(x + cw // 2, 96, 1, GREY, lab)
        if i:
            cv.vline(x, 78, 106, GREY)
    cv.hline(8, 1015, 108, INK, 1)
    # UTC timeline
    cv.text(16, 116, 1, RED, "THE DAY IN UTC")
    tx = 150
    for t, label in TIMELINE:
        cv.text(tx, 116, 1, INK, t)
        tx += cv.text_w(1, t) + 8
        cv.circle(tx - 2, 119, 3, RED, fill=True)
        cv.text(tx + 6, 116, 1, INK, label)
        tx += 6 + cv.text_w(1, label) + 18
    cv.hline(8, 1015, 130, INK, 2)
    # leads
    lw = 328
    for i, (kick, head, stand, claim, fn) in enumerate(LEADS):
        x = 8 + i * (lw + 12)
        fn(cv, x, 138, lw, 128)
        cv.frame(x, 138, lw, 128, INK, 2)
        cv.text(x, 272, 1, RED, kick)
        lines = cv.wrap(3, head, lw)
        yy = 286
        for ln in lines:
            cv.text(x, yy, 3, INK, ln)
            yy += 22
        sl = cv.wrap(1, stand, lw)
        yy = 356
        for ln in sl:
            cv.text(x, yy, 1, INK, ln)
            yy += 10
        tag(cv, x, 396, claim)
    cv.hline(8, 1015, 424, INK, 2)
    # cards: 2 rows x 5
    cardw, cardh = 196, 114
    for i, (kick, head, fn) in enumerate(CARDS):
        r, c = divmod(i, 5)
        x = 8 + c * (cardw + 8)
        y = 432 + r * (cardh + 6)
        fn(cv, x, y, cardw, 48)
        cv.frame(x, y, cardw, 48, INK, 1)
        cv.text(x, y + 52, 1, RED, kick)
        lines = cv.wrap(2, head, cardw)
        yy = y + 64
        for ln in lines[:3]:
            cv.text(x, yy, 2, INK, ln)
            yy += 15
    cv.hline(8, 1015, 668, INK, 2)
    # map + date check
    cv.text(16, 676, 1, RED, "THE WORLD TODAY - WHERE THE NEWS HAPPENED")
    draw_map(cv, 8, 690, 492, 158)
    dx = 512
    cv.frame(dx, 676, 504, 172, RED, 2)
    cv.text(dx + 10, 684, 1, RED, "DATE CHECK - NOT TODAY, NOT ON THIS PAGE")
    yy = 702
    for ex in EXCLUDED:
        cv.text(dx + 10, yy, 1, INK, "X  " + ex)
        yy += 11
    cv.text(dx + 10, yy + 2, 1, GREY, "NO VERIFIED 29 NOV STORY FROM AFRICA OR")
    cv.text(dx + 10, yy + 12, 1, GREY, "OCEANIA WAS FOUND IN TIME; NONE INVENTED.")
    cv.hline(8, 1015, 856, INK, 2)
    # digest
    cv.text(16, 864, 1, RED, "THE REST OF THE DAY - IN ONE LINE EACH")
    for i, item in enumerate(DIGEST):
        col, row = divmod(i, 12)
        x = 8 + col * 508
        y = 880 + row * 10
        cv.text(x, y, 1, INK, "- " + item)
    cv.hline(8, 1015, 1002, INK, 1)
    cv.text(16, 1006, 1, GREY,
            "SOURCES: REUTERS, NYT, BBC, GUARDIAN, ESPN, FOX, NPR, CNBC, THE HINDU, NDTV, AL JAZEERA, FINNHUB.")
    cv.text(16, 1015, 1, GREY,
            "ALL STORIES 29 NOV 2026. 37 STORIES. DRAWN BY PROGRAM. MAKE.FUN NEWS-IMAGE-20261129.")
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, cv.w, cv.h))


if __name__ == "__main__":
    main()
