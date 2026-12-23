from common import L7, list_detail
from text import K


def code(o):
    o = K.ops(o)
    list_detail(o, [("Rate some books", "Give 1 to 5 stars."), ("Choose your mood", "Exciting, calm, funny or thoughtful."), ("Get suggestions", "See a score and the reasons.")],
        card='''
        <h2 class="h5 mb-1">{{ book.title }}</h2>
        <p class="text-secondary mb-2">{{ book.author|default:"Unknown author" }} | {{ book.get_genre_display }}</p>
        <p>{{ book.description|truncatewords:18 }}</p>
''', detail='''
    <h1 class="h3">{{ book.title }}</h1>
    <p class="text-secondary">
      {{ book.author|default:"Unknown author" }} | {{ book.get_genre_display }}
      {% if book.year %}| First published {{ book.year }}{% endif %}
    </p>
    <p>{% for mood in book.mood_list %}<span class="badge text-bg-light border me-1">{{ mood }}</span>{% endfor %}</p>
    {{ book.description|linebreaks }}
''', heading="Books")


LESSON = K.lesson(L7,
    analogy="The list page is a library shelf where you see only the backs of the books. The detail page is when you pull one out and read the cover. The number (pk) is the sticker on the book.",
    code=L7["code"][:2] + [("books/templates/books/book_detail.html", "<h1", 5, "Show one book", ["`get_genre_display` shows Science fiction, not the saved word science.", "`{% if %}` hides the year when it is empty."])],
    expected=["`/books/` shows 24 book cards", "Read more opens the full book with its moods", "`/books/999/` shows Page not found"])
