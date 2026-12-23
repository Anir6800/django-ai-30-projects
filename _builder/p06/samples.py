"""Sample leaf photos for Projects 6 and 29, drawn with Pillow."""
import math, random
from common import canvas, finish

def leaf(path, base=(58, 128, 52), spots=None, patches=None, seed=1):
    """spots: (colour, ring colour, count, size). patches: (colour, count, size) with soft edges."""
    from PIL import Image, ImageDraw, ImageFilter
    img, d = canvas(top=(150, 158, 168), bottom=(122, 130, 140))
    w, h = img.size; rnd = random.Random(seed)
    cx, cy, a, b = w / 2, h / 2 - 10, 720, 470
    edge = []
    for i in range(361):
        t = math.radians(i); r = 1 + 0.02 * math.sin(22 * t)
        x = math.cos(t); y = math.sin(t) * (1 - 0.35 * abs(x) ** 3)
        edge.append((cx + a * r * x, cy + b * r * y))
    mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).polygon(edge, fill=255)
    top = Image.new("RGB", img.size, base); t = ImageDraw.Draw(top)
    inside = lambda: (cx + a * 0.8 * rnd.uniform(-1, 1), cy + b * 0.72 * rnd.uniform(-1, 1))
    if patches:
        colour, count, size = patches
        soft = Image.new("L", img.size, 0); s = ImageDraw.Draw(soft)
        for _ in range(count):
            x, y = inside(); q = size * rnd.uniform(0.6, 1.2); s.ellipse([x - q, y - q * .75, x + q, y + q * .75], fill=235)
        top.paste(Image.new("RGB", img.size, colour), mask=soft.filter(ImageFilter.GaussianBlur(22))); t = ImageDraw.Draw(top)
    if spots:
        colour, ring, count, size = spots
        for _ in range(count):
            x, y = inside(); q = size * rnd.uniform(0.6, 1.3)
            for k, c in ((1.35, ring), (1, colour), (0.6, tuple(int(v * .75) for v in colour)), (0.3, colour)):
                t.ellipse([x - q * k, y - q * k, x + q * k, y + q * k], fill=c)
    vein = tuple(min(255, int(v * 1.35) + 12) for v in base)
    t.line([(cx - a, cy), (cx + a, cy)], fill=vein, width=16)
    for i in range(-5, 6):
        x = cx + i * 120
        for sign in (-1, 1): t.line([(x, cy), (x + 170, cy + sign * 420)], fill=vein, width=7)
    img.paste(top, mask=mask)
    d = ImageDraw.Draw(img); d.line([(cx - a - 120, cy + 30), (cx - a + 8, cy)], fill=tuple(int(v * .8) for v in base), width=26)
    finish(img, path, seed)

HEALTHY = lambda p: leaf(p)
BROWN = lambda p: leaf(p, base=(72, 128, 50), spots=((112, 66, 30), (178, 160, 56), 34, 62), seed=5)
YELLOW = lambda p: leaf(p, base=(104, 146, 48), patches=((214, 194, 54), 46, 170), seed=6)
WHITE = lambda p: leaf(p, base=(66, 124, 58), patches=((226, 230, 224), 34, 120), seed=7)
