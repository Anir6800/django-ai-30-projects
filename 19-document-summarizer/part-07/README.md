# Part 07: List and detail pages

**Project:** Smart Document Summarizer | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read documents from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/documents/ in your browser.

## Build it yourself, step by step

1. Write `document_list` and `document_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `document_list.html` and `document_detail.html`.
4. Add a Documents link to the menu.

## Files in this part

| File | Status |
|---|---|
| `docs/templates/docs/base.html` | changed |
| `docs/templates/docs/document_detail.html` | new |
| `docs/templates/docs/document_list.html` | new |
| `docs/templates/docs/home.html` | changed |
| `docs/urls.py` | changed |
| `docs/views.py` | changed |

## Code explained

### Two database views

`docs/views.py`

```python
def document_list(request):
    documents = Document.objects.all()
    return render(request, "docs/document_list.html", {"documents": documents})


def document_detail(request, pk):
    document = get_object_or_404(Document, pk=pk)
    return render(request, "docs/document_detail.html", {"document": document})
```

- `objects.all()` reads every document.
- `get_object_or_404` finds one document or shows a 404.

### A URL with a number

`docs/urls.py`

```python
path("documents/", views.document_list, name="document_list"),
path("documents/<int:pk>/", views.document_detail, name="document_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each document

`docs/templates/docs/document_list.html`

```html
{% for document in documents %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ document.title }}</h2>
      <p class="text-secondary mb-2">
        {{ document.category }} | {{ document.text|wordcount }} words
      </p>
      <p>{{ document.text|truncatewords:18 }}</p>
      <a href="{% url 'document_detail' document.pk %}">Read document</a>
    </div>
  </div>
```

- `wordcount` counts the words, and `truncatewords:18` shows only the start.
- `{% url %}` builds the link with the document's number.

## Expected output

- `/documents/` shows five document cards
- Read document opens the full text
- `/documents/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'document_detail' document.pk %}`. |
| `document_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
