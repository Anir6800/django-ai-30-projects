# Part 07: List and detail pages

**Project:** AI News Summary and Bias Detector | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read articles from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

A list page is like the front page of a newspaper. It shows only headlines. The page number beside a headline (pk) tells you where to find the full story.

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

Open http://127.0.0.1:8000/articles/ in your browser.

## Build it yourself, step by step

1. Write `article_list` and `article_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `article_list.html` and `article_detail.html`.
4. Add a Articles link to the menu.

## Files in this part

| File | Status |
|---|---|
| `news/templates/news/article_detail.html` | new |
| `news/templates/news/article_list.html` | new |
| `news/templates/news/base.html` | changed |
| `news/templates/news/home.html` | changed |
| `news/urls.py` | changed |
| `news/views.py` | changed |

## Code explained

### Two database views

`news/views.py`

```python
def article_list(request):
    articles = Article.objects.all()
    return render(request, "news/article_list.html", {"articles": articles})


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, "news/article_detail.html", {"article": article})
```

- `objects.all()` reads every article.
- `get_object_or_404` finds one article or shows a 404.

### A URL with a number

`news/urls.py`

```python
path("articles/", views.article_list, name="article_list"),
path("articles/<int:pk>/", views.article_detail, name="article_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each article

`news/templates/news/article_list.html`

```html
{% for article in articles %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ article.title }}</h2>
      <p class="text-secondary mb-2">
        {{ article.source_name }} | {{ article.category }}
      </p>
      <p>{{ article.text|truncatewords:18 }}</p>
      <a href="{% url 'article_detail' article.pk %}">Read article</a>
    </div>
  </div>
```

- `article.category` prints the name of the linked category.
- `{% url %}` builds the link with the article's number.

## Expected output

- `/articles/` shows six article cards
- Read article opens the full story
- `/articles/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'article_detail' article.pk %}`. |
| `article_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
