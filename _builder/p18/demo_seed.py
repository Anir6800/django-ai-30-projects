from django.contrib.auth.models import User
from movies.models import Movie, WatchItem
from movies.services.make_pick import make_pick

user = User.objects.create_user("demo", password="demo-pass-123")
Movie.objects.create(owner=user, title="Our College Trip (sample)", genre="comedy", moods="funny, relaxing", language="hi", minutes=45, year=2024,
    description="An invented sample film that shows how a private film looks. Only the demo account can see it.")
for title, status, rating in [("Laddoo Heist", "watched", 5), ("The Slow Robot", "watched", 4), ("The Cellar Whistler", "watched", 2), ("Backwater Detective Club", "watched", 4),
        ("Nine Doors of Mr Finch", "watched", 3), ("Orbit of Glass", "want", None), ("The Quiet Ferry", "want", None)]:
    WatchItem.objects.create(owner=user, movie=Movie.objects.get(title=title), status=status, rating=rating)
for moods, genre, language, minutes in [(["scary"], "", "", None), (["inspiring", "exciting"], "", "te", 150), (["funny", "relaxing"], "comedy", "hi", 120)]:
    make_pick(user, moods=moods, genre=genre, language=language, max_minutes=minutes)
