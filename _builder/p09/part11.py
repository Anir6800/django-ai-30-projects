from common import *

code, LESSON = part11(
    seed_pairs=[("get_or_create(title=title, defaults=values)", "get_or_create(title=title, owner=None, defaults=values)")],
    heading='''        <h2 class="h5 mb-1">{{ snippet.title }}</h2>
''')
