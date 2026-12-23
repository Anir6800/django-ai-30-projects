"""Sample photos for Project 22, drawn with Pillow."""
from common import canvas, finish

SHADOW = (176, 168, 156)

def phone(path):
    img, d = canvas(seed=1)
    d.ellipse([560, 1030, 1060, 1110], fill=SHADOW)
    d.rounded_rectangle([590, 110, 1010, 1070], 60, fill=(28, 32, 42)); d.rounded_rectangle([616, 140, 984, 1040], 40, fill=(46, 92, 160))
    d.polygon([(616, 760), (800, 560), (984, 720), (984, 1000), (616, 1000)], fill=(34, 66, 122)); d.ellipse([840, 230, 930, 320], fill=(250, 214, 110))
    for i in range(3): d.rounded_rectangle([655 + i * 105, 890, 735 + i * 105, 970], 20, fill=[(240, 120, 60), (90, 180, 110), (235, 235, 240)][i])
    d.rounded_rectangle([760, 150, 840, 172], 10, fill=(28, 32, 42)); finish(img, path, 1)

def laptop(path):
    img, d = canvas(seed=2)
    d.ellipse([230, 960, 1370, 1080], fill=SHADOW)
    d.rounded_rectangle([380, 230, 1220, 800], 30, fill=(60, 64, 72)); d.rectangle([412, 262, 1188, 768], fill=(20, 28, 44))
    for i, (x, w, c) in enumerate(((0, 300, (120, 200, 140)), (50, 380, (130, 170, 240)), (50, 240, (240, 190, 100)), (100, 330, (130, 170, 240)), (50, 180, (220, 120, 120)), (0, 260, (120, 200, 140)))):
        d.rounded_rectangle([460 + x, 320 + i * 66, 460 + x + w, 344 + i * 66], 10, fill=c)
    d.polygon([(380, 800), (1220, 800), (1370, 1010), (230, 1010)], fill=(168, 172, 180)); d.polygon([(430, 826), (1170, 826), (1240, 930), (360, 930)], fill=(74, 78, 88))
    d.rounded_rectangle([690, 945, 910, 995], 8, fill=(140, 144, 152)); finish(img, path, 2)

def bicycle(path):
    img, d = canvas(seed=3); red, dark = (196, 48, 40), (44, 46, 52)
    d.ellipse([200, 1000, 1420, 1080], fill=SHADOW)
    import math
    for cx in (450, 1160):
        d.ellipse([cx - 230, 560, cx + 230, 1020], outline=dark, width=26)
        for k in range(12):
            a = math.pi * k / 6; d.line([(cx, 790), (cx + 205 * math.cos(a), 790 + 205 * math.sin(a))], fill=(140, 144, 150), width=5)
        d.ellipse([cx - 24, 766, cx + 24, 814], fill=dark)
    back, front, crank, seat, head = (450, 790), (1160, 790), (760, 800), (660, 440), (1040, 420)
    for a, b in ((back, crank), (crank, seat), (seat, back), (seat, head), (crank, head), (head, front)): d.line([a, b], fill=red, width=26)
    d.line([seat, (640, 380)], fill=dark, width=18); d.rounded_rectangle([560, 350, 730, 390], 18, fill=dark)
    d.line([head, (1022, 330)], fill=dark, width=18); d.line([(1022, 330), (1130, 300)], fill=dark, width=20)
    d.ellipse([705, 745, 815, 855], outline=dark, width=16); d.line([crank, (820, 890)], fill=dark, width=14); d.rectangle([790, 884, 860, 902], fill=dark)
    finish(img, path, 3)

def books(path):
    img, d = canvas(seed=4)
    d.ellipse([360, 990, 1260, 1080], fill=SHADOW)
    for i, (x, w, c) in enumerate(((420, 780, (38, 92, 150)), (470, 700, (214, 158, 46)), (440, 740, (58, 128, 84)))):
        y = 860 - i * 170
        d.rounded_rectangle([x, y, x + w, y + 165], 14, fill=c); d.rectangle([x + 40, y + 24, x + w, y + 141], fill=(244, 240, 228))
        for k in range(4): d.line([(x + 44, y + 46 + k * 24), (x + w, y + 46 + k * 24)], fill=(208, 202, 188), width=3)
        d.rounded_rectangle([x, y, x + 60, y + 165], 14, fill=c)
    finish(img, path, 4)

def chair(path):
    img, d = canvas(seed=5); wood, light = (142, 92, 52), (172, 118, 70)
    d.ellipse([480, 1040, 1140, 1130], fill=SHADOW)
    for x in (590, 1000): d.rectangle([x, 130, x + 44, 700], fill=wood)
    for y in (170, 290, 410): d.rounded_rectangle([600, y, 1034, y + 62], 14, fill=light)
    for x, bottom in ((590, 1010), (1000, 1010), (510, 1090), (1080, 1090)): d.rectangle([x, 700, x + 44, bottom], fill=wood)
    d.polygon([(580, 640), (1054, 640), (1134, 740), (500, 740)], fill=light); d.rectangle([500, 740, 1134, 784], fill=wood); d.rectangle([530, 900, 1110, 930], fill=wood)
    finish(img, path, 5)
