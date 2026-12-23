from common import L11, owner
from text import K


def code(o):
    o = K.ops(o)
    owner(o, '''        <h2 class="h5 mb-1"><span class="dot''')
    o.replace("outfits/admin.py", '"warmth", "rain_safe"]', '"warmth", "owner"]')
    o.replace("outfits/management/commands/seed_demo.py", "get_or_create(name=name, defaults", "get_or_create(name=name, owner=None, defaults")


LESSON = K.lesson(L11, analogy="In a hostel, everyone may use the raincoats near the door. But the clothes in your own locker are yours. Nobody else can open your locker.")
