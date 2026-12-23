"""Sample photos for Project 11, drawn with Pillow."""
import random
from common import canvas, finish

def sunset(path):
    img, d = canvas(top=(250, 150, 60), bottom=(120, 50, 90))
    for r, c in ((210, (255, 190, 90)), (150, (255, 225, 140))): d.ellipse([800 - r, 560 - r, 800 + r, 560 + r], fill=c)
    d.polygon([(0, 820), (330, 560), (640, 830), (980, 610), (1340, 840), (1600, 680), (1600, 1200), (0, 1200)], fill=(74, 34, 66))
    d.polygon([(0, 980), (420, 800), (900, 1000), (1300, 860), (1600, 960), (1600, 1200), (0, 1200)], fill=(38, 20, 44))
    finish(img, path, 1)

def food(path):
    img, d = canvas(top=(120, 78, 48), bottom=(92, 56, 34))
    d.ellipse([280, 90, 1320, 1130], fill=(246, 244, 238)); d.ellipse([370, 180, 1230, 1040], fill=(228, 224, 214))
    d.ellipse([430, 240, 1170, 980], fill=(236, 178, 70))
    rnd = random.Random(2)
    for _ in range(60):
        x, y = rnd.gauss(800, 130), rnd.gauss(610, 130); c = rnd.choice([(196, 60, 36), (70, 130, 50), (250, 214, 110)])
        d.ellipse([x - 26, y - 18, x + 26, y + 18], fill=c)
    finish(img, path, 2)

def beach(path):
    img, d = canvas(600, 800, top=(120, 190, 240), bottom=(205, 232, 250))
    d.ellipse([820, 130, 1010, 320], fill=(255, 238, 170))
    d.rectangle([0, 720, 1200, 1150], fill=(28, 120, 190)); d.rectangle([0, 1130, 1200, 1180], fill=(238, 246, 250)); d.rectangle([0, 1170, 1200, 1600], fill=(236, 212, 160))
    d.line([(600, 560), (600, 960)], fill=(110, 72, 44), width=16)
    d.polygon([(620, 580), (620, 900), (860, 900)], fill=(214, 60, 60)); d.polygon([(580, 660), (580, 900), (420, 900)], fill=(250, 236, 214))
    d.polygon([(360, 930), (900, 930), (800, 1040), (460, 1040)], fill=(118, 74, 44))
    finish(img, path, 3)
