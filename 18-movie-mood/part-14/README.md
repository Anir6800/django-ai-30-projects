# Part 14: Connect real films from TMDB

**Project:** Movie Mood Recommendation App | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Get real films from the free TMDB API, and use our sample films when there is no token.

After this part you can:

- Keep a token secret in .env
- Call an outside API from Python
- Handle errors with a fallback

## The idea in simple words

Our cinema has 24 films in its own box. TMDB is a huge film store in another city. If the phone line to the store is dead, we still show a film from our own box.

- **API token:** A password for a service. Never put it in code or on GitHub.
- **Parameters:** The wishes we send with the request, such as language and length.
- **Fallback:** A second plan that keeps the app working when the first one fails.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/pick/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env` and load it in settings.
3. Optional: make a free account on themoviedb.org, open Settings, then API, and copy the API Read Access Token to `TMDB_TOKEN=`.
4. Write `services/tmdb.py`.
5. Show the source in `_result.html`.
6. Keep the TMDB notice on the page. TMDB asks for the notice and its logo when you use its data.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `movies/services/picker.py` | changed |
| `movies/services/tmdb.py` | new |
| `movies/templates/movies/_result.html` | changed |
| `movies/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try TMDB, then samples

`movies/services/tmdb.py`

```python
def get_movies(samples, wishes):
    """Returns (films, source). Source is "tmdb" or "demo"."""
    if settings.TMDB_TOKEN:
        try:
            movies = ask_tmdb(**wishes)
            if movies:
                return movies, "tmdb"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so the token never reaches the logs.
            logger.warning("TMDB failed: %s", type(error).__name__)
    return samples, "demo"
```

- No token means sample films.
- A network problem or an empty answer also gives sample films.

### The API call

`movies/services/tmdb.py`

```python
response = requests.get(
    API_URL,
    headers={"Authorization": f"Bearer {settings.TMDB_TOKEN}"},
    params={name: value for name, value in params.items() if value},
    timeout=15,
)
response.raise_for_status()
films = [make_movie(film, genre) for film in response.json().get("results", [])]
return [film for film in films if film]
```

- The token goes in a header, not in the address.
- Empty wishes are not sent.
- `timeout` stops us from waiting forever.

### Change their data to our data

`movies/services/tmdb.py`

```python
movie = Movie(
    title=film["title"], genre=wanted_genre if wanted_genre in genres else genres[0],
    moods=", ".join(moods), language=film.get("original_language", ""),
    year=(film.get("release_date") or "")[:4] or None,
)
movie.link = f"https://www.themoviedb.org/movie/{film.get('id')}"
return movie
```

- TMDB films become normal `Movie` objects.
- So the same scoring works for both.
- We do not save them in our database.

## Expected output

- Without a token: sample films with a Demo mode badge
- With a token: real films with a Real films from TMDB badge
- The page works even when the internet is off

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Demo mode is still showing with a token | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| `401 Unauthorized` | Copy the long API Read Access Token, not the short API key. |
| The token was uploaded to GitHub | Make a new token on the TMDB website immediately. |

## Quick quiz

1. Why is the token in .env?

   <details><summary>Answer</summary>To keep it out of the code and GitHub.</details>

2. Does TMDB know our moods?

   <details><summary>Answer</summary>No. We choose genres that usually fit the mood.</details>

3. What happens when TMDB does not answer?

   <details><summary>Answer</summary>The app shows sample films and says so.</details>

---

Next: [Part 15](../part-15/README.md)
