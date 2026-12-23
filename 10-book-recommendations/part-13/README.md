# Part 13: Main logic: recommend books

**Project:** AI Book Recommendation Platform | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Learn the user's taste from ratings, give every new book a score and explain the reasons.

After this part you can:

- Turn stars into plus and minus points
- Combine three scores into one percentage
- Write a reason for every suggestion

## The idea in simple words

A good bookshop owner remembers you. You loved two detective stories and did not finish the sad one. So he shows you another detective story and says why.

- **Content-based:** We compare the books themselves: genre and moods. We do not need other users.
- **Weight:** Genre counts 40 points, your usual moods 30, your mood today 30.
- **Explainable:** Every score has a reason that a person can check.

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

Open http://127.0.0.1:8000/suggest/ in your browser.

## Build it yourself, step by step

1. Write `learn_taste` and `score_book` in `services/recommender.py`.
2. Add `find_reasons` and `recommend`.
3. Create `RecommendForm` with moods and genre.
4. Write the `suggest` view and URL.
5. Create `suggest.html` and `_result.html`.
6. Rate three books and test with the mood Exciting.

## Files in this part

| File | Status |
|---|---|
| `books/forms.py` | changed |
| `books/services/__init__.py` | new |
| `books/services/recommender.py` | new |
| `books/templates/books/_result.html` | new |
| `books/templates/books/base.html` | changed |
| `books/templates/books/home.html` | changed |
| `books/templates/books/suggest.html` | new |
| `books/urls.py` | changed |
| `books/views.py` | changed |

## Code explained

### Stars become points

`books/services/recommender.py`

```python
def learn_taste(readings):
    """5 stars give +2, 4 stars +1, 3 stars 0, 2 stars -1 and 1 star -2."""
    genres, moods = Counter(), Counter()
    for reading in readings:
        if reading.rating:
            genres[reading.book.genre] += reading.rating - 3
            for mood in reading.book.mood_list():
                moods[mood] += reading.rating - 3
    return genres, moods
```

- Good books add points to their genre and moods.
- Bad books take points away.
- 3 stars change nothing.

### Three parts, one score

`books/services/recommender.py`

```python
def score_book(book, genres, moods, today):
    book_moods = book.mood_list()
    average = sum(moods[mood] for mood in book_moods) / max(len(book_moods), 1)
    points = GENRE_POINTS * share(genres[book.genre], genres)
    points += TASTE_POINTS * share(average, moods)
    possible = GENRE_POINTS + TASTE_POINTS if max(genres.values(), default=0) > 0 else 0
    if today:
        points += MOOD_POINTS * len(set(today) & set(book_moods)) / len(today)
        possible += MOOD_POINTS
    return round(100 * points / possible) if possible else 0
```

- `possible` is the biggest number of points for this user.
- A new user has only the mood part, and the score still works.

### Say why

`books/services/recommender.py`

```python
same_genre = [r.book.title for r in liked if r.book.genre == book.genre]
if same_genre:
    reasons.append(f"You liked {same_genre[0]}, also {book.get_genre_display().lower()}")
```

- The reason names a book that the user really liked.
- Without a reason, the book is not suggested.

## Expected output

- Your best matches come first, each with a percentage
- Every book shows one or more reasons
- Books on your reading list are never suggested

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `division by zero` | A new user has no ratings. Check `possible` before you divide. |
| The same books are suggested again | Leave out books that are already on the reading list. |
| One bad rating removes a full genre | Add all points of a genre together before you decide. |

## Quick quiz

1. How many points does a 5-star rating add?

   <details><summary>Answer</summary>2, because 5 - 3 = 2.</details>

2. Why do we show reasons?

   <details><summary>Answer</summary>So the user can understand and trust the suggestion.</details>

3. What is content-based recommendation?

   <details><summary>Answer</summary>It compares the books, not the users.</details>

---

Next: [Part 14](../part-14/README.md)
