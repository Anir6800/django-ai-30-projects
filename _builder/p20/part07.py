from common import *

code, LESSON = part7(
    card='''
        <h2 class="h5 mb-1">{{ template.name }}</h2>
        <p class="text-secondary mb-2">For: {{ template.get_intent_display }}</p>
        <p>{{ template.body|truncatewords:16 }}</p>
''',
    detail='''
    <h1 class="h3">{{ template.name }}</h1>
    <p class="text-secondary">For: {{ template.get_intent_display }}</p>
    {{ template.body|linebreaks }}
''',
    n_text="six template cards", last_look="Read more opens the full text")
