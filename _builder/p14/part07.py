from common import *

code, LESSON = part7(
    card='''
        <h2 class="h5 mb-1">{{ draft.title }}</h2>
        <p>{{ draft.text|truncatewords:18 }}</p>
''',
    detail='''
    <h1 class="h3">{{ draft.title }}</h1>
    <p class="text-secondary">Added {{ draft.created_at|date:"d M Y" }}</p>
    {{ draft.text|linebreaks }}
''',
    n_text="six draft cards", last_look="Read more opens the full text")
