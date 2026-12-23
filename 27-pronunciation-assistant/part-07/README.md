# Part 07: List and detail pages

**Project:** AI Language Pronunciation Assistant | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read phrases from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.

- **ORM:** Django's way to talk to the database using Python, not SQL.
- **Primary key (pk):** A unique number for every row.
- **404:** The web's answer for `this page does not exist`.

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

Open http://127.0.0.1:8000/phrases/ in your browser.

## Build it yourself, step by step

1. Write `phrase_list` and `phrase_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `phrase_list.html` and `phrase_detail.html`.
4. Add a Phrases link to the menu.

## Files in this part

| File | Status |
|---|---|
| `speaking/templates/speaking/base.html` | changed |
| `speaking/templates/speaking/home.html` | changed |
| `speaking/templates/speaking/phrase_detail.html` | new |
| `speaking/templates/speaking/phrase_list.html` | new |
| `speaking/urls.py` | changed |
| `speaking/views.py` | changed |

## Code explained

### Two database views

`speaking/views.py`

```python
def phrase_list(request):
    phrases = Phrase.objects.all()
    return render(request, "speaking/phrase_list.html", {"phrases": phrases})


def phrase_detail(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk)
    return render(request, "speaking/phrase_detail.html", {"phrase": phrase})
```

- `objects.all()` reads every phrase.
- `get_object_or_404` finds one phrase or shows a 404.

### A URL with a number

`speaking/urls.py`

```python
path("phrases/", views.phrase_list, name="phrase_list"),
path("phrases/<int:pk>/", views.phrase_detail, name="phrase_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each phrase

`speaking/templates/speaking/phrase_list.html`

```html
<h2 class="h5 mb-1" lang="{{ phrase.language.code }}">{{ phrase.text }}</h2>
<p class="mb-2">{{ phrase.meaning }}</p>
<p class="text-secondary mb-2">
  {{ phrase.language }} | {{ phrase.get_level_display }}
</p>
<a href="{% url 'phrase_detail' phrase.pk %}">Open phrase</a>
```

- `lang` tells the browser the language of the text.
- `get_level_display` shows Easy, not easy.
- `{% url %}` builds the link with the phrase's number.

## Expected output

- `/phrases/` shows 24 phrase cards
- Open phrase shows one phrase and its meaning
- `/phrases/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'phrase_detail' phrase.pk %}`. |
| `phrase_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
