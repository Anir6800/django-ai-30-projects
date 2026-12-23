from common import L11, owner
from text import K


def code(o):
    o = K.ops(o)
    owner(o, '''        <h2 class="h5 mb-1">{{ book.title }}</h2>
''')
    o.replace("books/admin.py", '"moods", "year"]', '"moods", "owner"]')
    o.replace("books/management/commands/seed_demo.py", "get_or_create(title=title, defaults", "get_or_create(title=title, owner=None, defaults")


LESSON = K.lesson(L11, analogy="The books in the reading hall are for everyone. But the books in your own bag are yours. Nobody may open your bag, and you cannot write in the library's books.")
