from aikit import part21

code, LESSON = part21(
    app="movies", brand="Movie Mood", title="Film friend",
    does='''The app suggests films for the user's mood, genre, language and free time, and shows a score with reasons.
Pages: Films (sample films and the user's own films), Pick a film (choose mood, genre, language and time), Watchlist (want to watch or watched, with a rating from 1 to 5), History (old results), Dashboard (charts).
Mood counts 40 points, genre 25, language 20 and time 15. Only the chosen wishes count. Watched films are left out.
The sample films are invented for this course.
Topic: films, genres, moods and how to choose something to watch.''',
    share="titles, status and ratings of your watchlist",
    facts='''
def my_facts(user):
    """The watchlist of this user: only titles, status and ratings."""
    lines = []
    for item in user.watchlist.select_related("movie")[:10]:
        rating = f", rating {item.rating} of 5" if item.rating else ""
        lines.append(f"{item.movie.title} ({item.movie.get_genre_display()}): {item.get_status_display()}{rating}")
    return "\\n".join(lines) or "The watchlist is empty."

''',
    ideas=["How does the film score work?", "What kind of film is good after a long day?", "What is the difference between mystery and horror?"],
    features=[], ai=None)
