from common import L7, list_detail
from text import K


def code(o):
    o = K.ops(o)
    list_detail(o, [("Choose a mood", "Funny, exciting, relaxing or more."), ("Set your limits", "Genre, language and free time."), ("Get films", "See a score and the reasons.")],
        card='''
        <h2 class="h5 mb-1">{{ movie.title }}</h2>
        <p class="text-secondary mb-2">
          {{ movie.get_genre_display }} | {{ movie.get_language_display }} | {{ movie.minutes }} min
        </p>
        <p>{{ movie.description|truncatewords:18 }}</p>
''', detail='''
    <h1 class="h3">{{ movie.title }}</h1>
    <p class="text-secondary">
      {{ movie.get_genre_display }} | {{ movie.get_language_display }}
      | {{ movie.minutes }} minutes
      {% if movie.year %}| {{ movie.year }}{% endif %}
    </p>
    <p>{% for mood in movie.mood_list %}<span class="badge text-bg-light border me-1">{{ mood }}</span>{% endfor %}</p>
    {{ movie.description|linebreaks }}
''', heading="Films")
    o.replace("@T@movie_list.html", '''Films</h1>
</div>''', '''Films</h1>
</div>
<p class="text-secondary">The sample films are invented for this course.</p>''')
    o.replace("@T@movie_list.html", "No movies found.", "No films found.")
    o.replace("@T@movie_detail.html", "Back to movies", "Back to films")
    o.replace("@T@home.html", "Browse movies", "Browse films")


LESSON = K.lesson(L7,
    goal="Read films from the database and show them on a list page and a detail page.",
    analogy="The list page is the wall of posters in a cinema hall. The detail page is when you stop at one poster and read everything. The number (pk) is the screen number on your ticket.",
    code=[(L7["code"][0][0], "def @e@_list", 8, "Two database views", ["`objects.all()` reads every film.", "`get_object_or_404` finds one film or shows a 404."]), L7["code"][1],
          ("movies/templates/movies/movie_detail.html", "<h1", 6, "Show one film", ["`get_language_display` shows Hindi, not the saved code hi.", "`{% if %}` hides the year when it is empty."])],
    build=["Write `movie_list` and `movie_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `movie_list.html` and `movie_detail.html`.", "Add a Films link to the menu."],
    expected=["`/movies/` shows 24 film cards", "Read more opens the full film with its moods", "`/movies/999/` shows Page not found"],
    task=["Create a page that lists all films from the database.", "Create a detail page for one film.", "Show a 404 when the film does not exist.", "Add a Films link to the menu."],
    done=["All sample films are visible", "/movies/999/ shows a 404 page"], extra="Show the total number of films beside the heading.")
