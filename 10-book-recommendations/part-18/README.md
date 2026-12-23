# Part 18: Build a REST API

**Project:** AI Book Recommendation Platform | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

## Goal

Offer the same features as JSON, so a mobile app or another website can use them.

After this part you can:

- Create serializers
- Create API views with viewsets
- Test the API in the browser

## The idea in simple words

A website is a printed book with pages and pictures. An API is the plain text of that book. Another program can take the text and print it in its own style.

- **REST API:** Web addresses that send and receive data as JSON, not HTML.
- **Serializer:** Changes a Python object into JSON and checks incoming data.
- **ViewSet:** One class that gives list, detail, create and delete.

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

Open http://127.0.0.1:8000/api/ (login first) in your browser.

## Build it yourself, step by step

1. Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.
2. Create the folder `books/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `books/api/__init__.py` | new |
| `books/api/serializers.py` | new |
| `books/api/urls.py` | new |
| `books/api/views.py` | new |
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Object to JSON

`books/api/serializers.py`

```python
class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "author", "genre", "moods", "year", "description"]
```

- `fields` decides what is visible in the API.
- The owner is not shown.

### Read, add, change, delete

`books/api/views.py`

```python
class ReadingViewSet(viewsets.ModelViewSet):
    serializer_class = ReadingSerializer

    def get_queryset(self):
        return self.request.user.readings.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
```

- Only the user's own list is returned.
- The owner comes from the login, never from the data.

### Automatic URLs

`books/api/urls.py`

```python
router = DefaultRouter()
router.register("books", views.BookViewSet, basename="api-book")
router.register("reading", views.ReadingViewSet, basename="api-reading")
router.register("suggestions", views.SuggestionViewSet, basename="api-suggestion")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/books/` returns books as JSON
- Sending moods to `/api/suggestions/` creates a result
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `This book is already on your list` | Change the old row with PATCH. Do not send a second POST. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why reuse make_suggestion in the API?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
