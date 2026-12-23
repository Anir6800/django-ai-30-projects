"""Sample photos for Project 2, drawn with Pillow."""
from common import canvas, finish

DARK, METAL = (38, 38, 44), (150, 155, 162)

def bottle(path, x=0, shade=0, seed=1, star=False):
    img, d = canvas()
    b = (32 + shade, 84 + shade, 178 + shade)
    d.ellipse([600 + x, 1010, 1010 + x, 1090], fill=(176, 168, 156))
    d.rounded_rectangle([650 + x, 330, 950 + x, 1060], 60, fill=b)
    d.polygon([(650 + x, 390), (720 + x, 260), (880 + x, 260), (950 + x, 390)], fill=b)
    d.rounded_rectangle([715 + x, 130, 885 + x, 270], 24, fill=METAL)
    d.rounded_rectangle([690 + x, 400, 725 + x, 1000], 16, fill=tuple(min(255, c + 60) for c in b))
    if star:
        import math
        c = (815 + x, 720)
        d.polygon([(c[0] + (95 if i % 2 == 0 else 40) * math.sin(math.pi * i / 5), c[1] - (95 if i % 2 == 0 else 40) * math.cos(math.pi * i / 5)) for i in range(10)], fill=(247, 200, 40))
    finish(img, path, seed)

def bag(path):
    img, d = canvas(seed=3)
    d.ellipse([400, 1010, 1220, 1110], fill=(172, 164, 152))
    d.arc([640, 110, 960, 420], 180, 360, fill=DARK, width=36)
    d.rounded_rectangle([440, 250, 1160, 1070], 150, fill=DARK)
    d.rounded_rectangle([540, 640, 1060, 990], 50, fill=(56, 56, 64))
    for y in (420, 640): d.line([(540, y), (1060, y)], fill=METAL, width=12)
    d.rounded_rectangle([1010, 420, 1034, 500], 8, fill=METAL)
    finish(img, path, 3)

def keys(path):
    img, d = canvas(seed=4)
    d.ellipse([640, 180, 960, 500], outline=METAL, width=26)
    for x, y in ((560, 480), (760, 520), (940, 470)):
        d.ellipse([x, y, x + 150, y + 150], fill=METAL); d.ellipse([x + 50, y + 35, x + 100, y + 85], fill=(222, 216, 206))
        d.rectangle([x + 58, y + 140, x + 92, y + 470], fill=METAL)
        for k in (330, 390, 440): d.rectangle([x + 92, y + k, x + 130, y + k + 28], fill=METAL)
    d.rounded_rectangle([420, 290, 690, 410], 30, fill=(200, 38, 42))
    finish(img, path, 4)
