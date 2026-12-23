from common import *

code, LESSON = part7(
    card='''
        <h2 class="h5 mb-1">{{ snippet.title }}</h2>
        <p class="text-secondary mb-2">{{ snippet.goal|default:"No goal given" }}</p>
''',
    detail='''
    <h1 class="h3">{{ snippet.title }}</h1>
    <p class="text-secondary">
      {{ snippet.goal|default:"No goal given" }} | Added {{ snippet.created_at|date:"d M Y" }}
    </p>
    <pre class="bg-light border rounded p-3">{{ snippet.code }}</pre>
''',
    n_text="eight snippet cards", last_look="Read more opens the code with its line breaks")
LESSON["code"][2] = (T + "snippet_list.html", "{% for snippet", 9, "Show each snippet", ["The loop makes one card for every row.", "`default` shows a text when the goal is empty."])
