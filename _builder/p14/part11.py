from common import *

code, LESSON = part11(
    seed_pairs=[('get_or_create(title=title, defaults={"text": text})', 'get_or_create(title=title, owner=None, defaults={"text": text})')],
    heading='''        <h2 class="h5 mb-1">{{ draft.title }}</h2>
''')
