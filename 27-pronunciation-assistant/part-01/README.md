# Part 01: Set up Python and Django

**Project:** AI Language Pronunciation Assistant | **Day 1 of 20** | Slides: `lesson-01.pptx` | Task: `TASK.txt`

## Goal

Install Django in a virtual environment, create the project and see it running in the browser.

After this part you can:

- Create and activate a virtual environment
- Start a new Django project
- Run the development server

## The idea in simple words

A Django project is like a new office building. Today we only put up the building and switch on the lights. The rooms (apps) come later.

- **Virtual environment:** A private box of Python packages for one project, so projects do not disturb each other.
- **Django:** A Python framework that gives you ready parts for websites: pages, database, login and admin.
- **manage.py:** The remote control of your project. You use it to run the server and other commands.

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

1. Make a new folder and open a terminal in it.
2. Create and activate the virtual environment (commands are in README.md).
3. Run `pip install django`.
4. Run `django-admin startproject config .` and do not forget the dot at the end.
5. In `config/settings.py`, set `TIME_ZONE = 'Asia/Kolkata'`.
6. Run `python manage.py migrate`, then `python manage.py runserver`.

## Files in this part

| File | Status |
|---|---|
| `.gitignore` | new |
| `config/__init__.py` | new |
| `config/asgi.py` | new |
| `config/settings.py` | new |
| `config/urls.py` | new |
| `config/wsgi.py` | new |
| `manage.py` | new |
| `requirements.txt` | new |

## Code explained

### The settings file

`config/settings.py`

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]
```

- `INSTALLED_APPS` lists the parts Django switches on.
- Admin, login and sessions are already included.
- We will add our own app to this list tomorrow.

### The first URL

`config/urls.py`

```python
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
]
```

- `urlpatterns` connects a web address to code.
- Right now only `/admin/` exists.
- The home address shows Django's rocket page.

## Expected output

- The terminal says `Starting development server at http://127.0.0.1:8000/`
- The browser shows a rocket and `The install worked successfully!`

![Part 1 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `python` is not recognized | Install Python 3.10 or newer and tick `Add Python to PATH`. |
| `No module named django` | Activate the virtual environment, then install again. |
| `That port is already in use` | Run `python manage.py runserver 8001` instead. |

## Quick quiz

1. Why do we use a virtual environment?

   <details><summary>Answer</summary>To keep each project's packages separate.</details>

2. Which file do we use to run Django commands?

   <details><summary>Answer</summary>manage.py</details>

3. Which command starts the server?

   <details><summary>Answer</summary>python manage.py runserver</details>

---

Next: [Part 02](../part-02/README.md)
