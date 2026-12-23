from common import *

code, LESSON = part11(
    seed_pairs=[("get_or_create(product=product, rating=rating, text=text)", '''get_or_create(
                product=product, rating=rating, text=text, owner=None)''')],
    heading='''        <h2 class="h5 mb-1">{{ review.product }}</h2>
''')
