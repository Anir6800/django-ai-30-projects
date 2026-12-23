# Part 07: List and detail pages

**Project:** Image Caption and Hashtag Maker | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read posts from the database and show them on a list page and a detail page.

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

Open http://127.0.0.1:8000/posts/ in your browser.

## Build it yourself, step by step

1. Write `post_list` and `post_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `post_list.html` and `post_detail.html`.
4. Add a Posts link to the menu.

## Files in this part

| File | Status |
|---|---|
| `captions/static/captions/style.css` | changed |
| `captions/templates/captions/base.html` | changed |
| `captions/templates/captions/home.html` | changed |
| `captions/templates/captions/post_detail.html` | new |
| `captions/templates/captions/post_list.html` | new |
| `captions/urls.py` | changed |
| `captions/views.py` | changed |

## Code explained

### Two database views

`captions/views.py`

```python
def post_list(request):
    posts = Post.objects.select_related("topic")
    return render(request, "captions/post_list.html", {"posts": posts})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "captions/post_detail.html", {"post": post})
```

- `select_related` reads each post and its topic in one query.
- `get_object_or_404` finds one post or shows a 404.

### A URL with a number

`captions/urls.py`

```python
path("posts/", views.post_list, name="post_list"),
path("posts/<int:pk>/", views.post_detail, name="post_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each post

`captions/templates/captions/post_list.html`

```html
<h2 class="h5 mt-2 mb-1">{{ post.title }}</h2>
<p class="mb-1">{{ post.caption|default:"No caption yet"|truncatewords:14 }}</p>
<p class="small hashtags">{{ post.hashtags }}</p>
<a href="{% url 'post_detail' post.pk %}">Open</a>
```

- `default` prints a text when the caption is empty.
- `truncatewords:14` shows only the start.
- `{% url %}` builds the link with the post's number.

## Expected output

- `/posts/` shows seven post cards
- Open shows the full caption and hashtags
- `/posts/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the post number: `{% url 'post_detail' post.pk %}`. |
| `post_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does select_related do?

   <details><summary>Answer</summary>It reads the linked topic in the same query, so the page is faster.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
