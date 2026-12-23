from common import L11, owner
from text import K


def code(o):
    o = K.ops(o)
    owner(o, '''        <h2 class="h5 mb-1">{{ recipe.title }}</h2>
''')
    o.replace("recipes/admin.py", '"minutes", "created_at"', '"minutes", "owner"')
    o.replace("recipes/management/commands/seed_demo.py", "title=title, defaults", "title=title, owner=None, defaults")


LESSON = K.lesson(L11, analogy="Think of tiffin boxes on one table. Everybody uses the same table, but you open only the box with your own name.")
