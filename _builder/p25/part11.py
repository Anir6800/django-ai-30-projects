from common import L11, owner
from text import K


def code(o):
    o = K.ops(o)
    owner(o, '''        <h2 class="h5 mb-1">{{ recipe.title }}</h2>
''')
    o.replace("notebook/admin.py", '"servings", "minutes"]', '"minutes", "owner"]')
    o.replace("notebook/management/commands/seed_demo.py", "get_or_create(title=title, defaults", "get_or_create(title=title, owner=None, defaults")


LESSON = K.lesson(L11, analogy="Two sisters share one kitchen shelf, but each has her own notebook with her name on it. Both can read the printed cookbook. Nobody writes in the other's notebook.")
