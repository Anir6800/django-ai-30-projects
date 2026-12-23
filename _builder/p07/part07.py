from common import *

code, LESSON = part7(
    card='''
        <h2 class="h5 mb-1">{{ review.product }}</h2>
        <p class="text-secondary mb-2">Rating: {{ review.rating }} / 5</p>
        <p>{{ review.text|truncatewords:18 }}</p>
''',
    detail='''
    <h1 class="h3">{{ review.product }}</h1>
    <p class="text-secondary">
      Rating: {{ review.rating }} / 5 | Added {{ review.created_at|date:"d M Y" }}
    </p>
    {{ review.text|linebreaks }}
''',
    n_text="ten review cards", last_look="Read more opens the full review")
