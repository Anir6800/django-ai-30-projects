from common import *

code, LESSON = part11(
    seed_pairs=[("get_or_create(name=name, defaults=values)", "get_or_create(name=name, owner=None, defaults=values)")],
    heading='''        <h2 class="h5 mb-1">{{ template.name }}</h2>
''')
