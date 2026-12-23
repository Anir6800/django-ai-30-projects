from common import L11, owner
from text import K


def code(o):
    o = K.ops(o)
    owner(o, '''        <h2 class="h5 mb-1">{{ movie.title }}</h2>
''')
    o.replace("movies/models.py", "Sample movies (no owner) plus the user's own movies.", "Sample films (no owner) plus the user's own films.")
    o.replace("@T@movie_list.html", "My movie{%", "My film{%")
    o.replace("movies/admin.py", '"language", "minutes"]', '"minutes", "owner"]')
    o.replace("movies/management/commands/seed_demo.py", "get_or_create(title=title, defaults", "get_or_create(title=title, owner=None, defaults")


def words(x):
    """The shared lesson says movie. People say film, but names in the code stay the same."""
    if isinstance(x, (list, tuple)): return type(x)(words(v) for v in x)
    if not isinstance(x, str): return x
    x = K(x)
    for a, b in (("sample movies", "sample films"), ("Sample movies", "Sample films"), ("many movies", "many films"), ("own movies", "own films"), ("own movie", "own film"),
                 ("every movie", "every film"), ("each movie", "each film"), ("the movie ", "the film "), ("My movie", "My film"), ("your movie", "your film"), ("A's movie", "A's film")): x = x.replace(a, b)
    return x


LESSON = {k: words(v) for k, v in K.lesson(L11, analogy="Everyone in the hall sees the same big screen. But the videos on your phone are yours. Nobody else can open them, and you cannot change the film on the big screen.").items()}
