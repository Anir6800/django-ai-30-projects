# Part 02: Create an app, URLs and views

**Project:** AI Email Reply Generator | **Day 2 of 20** | Slides: `lesson-02.pptx` | Task: `TASK.txt`

## Goal

Create the mailhelper app and show your own text on two web pages.

After this part you can:

- Create a Django app
- Write a simple view function
- Connect a URL to a view

## The idea in simple words

Think of a restaurant. The URL is the order, urls.py is the waiter who carries it to the right cook, and the view is the cook who prepares the reply.

- **App:** One part of the project that does one piece of work. Ours is called mailhelper.
- **View:** A Python function that receives a request and returns a response.
- **URL pattern:** A rule that says which view answers which address.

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
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Run `python manage.py startapp mailhelper`.
2. Add `'mailhelper'` to `INSTALLED_APPS` in `config/settings.py`.
3. Write the two views in `mailhelper/views.py`.
4. Create `mailhelper/urls.py` with two paths.
5. Include it in `config/urls.py`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `mailhelper/__init__.py` | new |
| `mailhelper/admin.py` | new |
| `mailhelper/apps.py` | new |
| `mailhelper/migrations/__init__.py` | new |
| `mailhelper/models.py` | new |
| `mailhelper/tests.py` | new |
| `mailhelper/urls.py` | new |
| `mailhelper/views.py` | new |

## Code explained

### Two small views

`mailhelper/views.py`

```python
from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Email Reply Generator</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Write polite email replies.</p>")
```

- Every view receives `request`.
- `HttpResponse` sends text or HTML back.
- The function name can be anything clear.

### The app's URLs

`mailhelper/urls.py`

```python
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
]
```

- An empty string `""` means the home page.
- `name` lets us refer to a URL without typing its address.

### Join the app to the project

`config/urls.py`

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("mailhelper.urls")),
]
```

- `include` sends all other addresses to our app.
- Without this line, our pages are never found.

## Expected output

- `/` shows the project name as a heading
- `/about/` shows a short description

![Part 2 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Rocket page is still showing | Check that `config/urls.py` includes `mailhelper.urls`. |
| `Page not found (404)` for /about/ | Check the spelling and the last slash in `about/`. |
| `module has no attribute 'about'` | Save `views.py` and check the function name. |

## Quick quiz

1. What does a view return?

   <details><summary>Answer</summary>A response, for example an HttpResponse.</details>

2. Where do we register a new app?

   <details><summary>Answer</summary>In INSTALLED_APPS in settings.py.</details>

3. What does include() do?

   <details><summary>Answer</summary>It connects the app's URL list to the project.</details>

---

Next: [Part 03](../part-03/README.md)
