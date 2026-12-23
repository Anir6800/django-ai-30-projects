"""Sample leaf photos for Project 29, drawn with Pillow."""
import math
from common import canvas, finish

def blade(d, x, y, angle, length, width, colour, teeth=0, heart=False, veins=6):
    """One leaf. (x, y) is where the stem starts and angle is the direction of the tip."""
    c, s = math.cos(angle), math.sin(angle)
    at = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    def half(t):
        if heart: return width * (0.5 * math.sqrt(max(0, 1 - ((t - 0.28) / 0.38) ** 2)) if t < 0.28 else 0.5 * math.cos((t - 0.28) / 0.72 * math.pi / 2) ** 0.9)
        return width / 2 * math.sin(math.pi * t ** 0.85) ** 0.8
    steps = 240
    def side(sign):
        for i in range(steps + 1):
            t = i / steps; v = half(t)
            if teeth: v *= 1 + 0.09 * ((t * teeth) % 1) - 0.05
            yield at(length * t, sign * v)
    d.polygon(list(side(1)) + list(side(-1))[::-1], fill=colour)
    if heart:
        for sign in (1, -1):
            cx, cy = at(length * 0.12, sign * width * 0.24); r = width * 0.255
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    vein = tuple(min(255, int(v * 1.3) + 14) for v in colour)
    line = max(3, int(width / 45))
    d.line([at(0, 0), at(length * 0.96, 0)], fill=vein, width=line * 2)
    for i in range(1, veins + 1):
        t = i / (veins + 1.5)
        for sign in (1, -1): d.line([at(length * t, 0), at(length * min(0.97, t + 0.13), sign * half(min(0.97, t + 0.13)) * 0.82)], fill=vein, width=line)

def page(): return canvas(top=(156, 162, 172), bottom=(126, 134, 144))
def stem(d, a, b, colour, width=20): d.line([a, b], fill=colour, width=width)

def money_plant(path):
    img, d = page(); stem(d, (60, 700), (420, 600), (120, 150, 70), 26)
    blade(d, 400, 604, -0.06, 980, 860, (104, 172, 62), heart=True); finish(img, path, 1)

def hibiscus(path):
    img, d = page(); stem(d, (70, 760), (330, 690), (70, 90, 40), 24)
    blade(d, 320, 694, -0.16, 1080, 760, (44, 104, 46), teeth=17); finish(img, path, 2)

def neem(path):
    img, d = page(); stem(d, (60, 660), (1400, 560), (96, 108, 52), 16)
    for i in range(7):
        x = 230 + i * 170; y = 647 - i * 12.6
        for sign in (-1, 1): blade(d, x, y, sign * 1.02 - 0.08, 520 - abs(i - 2.5) * 34, 150, (48, 112, 44), teeth=11, veins=5)
    blade(d, 1390, 560, -0.08, 190, 80, (54, 120, 48), teeth=8, veins=4); finish(img, path, 3)

def mango(path):
    img, d = page(); stem(d, (40, 830), (170, 790), (100, 96, 48), 26)
    blade(d, 160, 794, -0.22, 1340, 330, (42, 98, 48), veins=13); finish(img, path, 4)
