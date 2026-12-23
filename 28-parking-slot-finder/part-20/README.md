# Part 20: Deployment and final demo

**Project:** Smart Parking Slot Finder | **Day 20 of 20** | Slides: `lesson-20.pptx` | Task: `TASK.txt`

## Goal

Make the project safe to put online and prepare your final presentation.

After this part you can:

- Keep settings outside the code
- Serve static files in production
- Give a clear project demo

## The idea in simple words

Until now you cooked at home. Going online is like opening a restaurant: the same food, but with locks, a licence and a clean kitchen.

- **DEBUG = False:** Hides code details from visitors when an error happens.
- **Environment variable:** A setting kept on the server, not in the code.
- **Gunicorn and WhiteNoise:** Gunicorn runs Django online. WhiteNoise serves the CSS files.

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
python manage.py test
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Install `whitenoise`, `gunicorn` and `python-dotenv`.
2. Read `DEBUG`, `SECRET_KEY` and `ALLOWED_HOSTS` from the environment or a `.env` file.
3. Add WhiteNoise and `STATIC_ROOT`.
4. Follow `DEPLOY.md` to go online.
5. Prepare the demo: sign up, search for tomorrow, book a car slot, open the busy hours, open the dashboard, open the API.
6. Use `final-presentation.pptx` from the main project folder.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `DEPLOY.md` | new |
| `Procfile` | new |
| `config/settings.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Settings from outside

`config/settings.py`

```python
DEBUG = os.getenv('DEBUG', 'True') == 'True'

SECRET_KEY = os.getenv('SECRET_KEY', '')
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured('Set SECRET_KEY when DEBUG is False.')
    SECRET_KEY = 'django-insecure-only-for-learning'
```

- Your computer uses easy default values.
- Online, the app refuses to start without a secret key.

### Extra safety online

`config/settings.py`

```python
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 3600
```

- Login cookies travel only over HTTPS.
- This block is inside `if not DEBUG`, so it is off on your computer.

### How the host starts the app

`Procfile`

```text
web: gunicorn config.wsgi
release: python manage.py migrate
```

- `web` starts the site.
- `release` updates the database first.

## Expected output

- The project works on your computer as before
- All 16 tests pass
- With `DEBUG=False` and no secret key, the app shows a clear error and stops

![Part 20 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `DisallowedHost` | Add your website address to `ALLOWED_HOSTS`. |
| No CSS online | Run `python manage.py collectstatic --noinput`. |
| Endless redirect or `https` on your computer | Set `DEBUG=True` in your local `.env`. |

## Quick quiz

1. Why must DEBUG be False online?

   <details><summary>Answer</summary>Error pages would show private code details.</details>

2. Where do we keep SECRET_KEY online?

   <details><summary>Answer</summary>In the host's environment variables.</details>

3. What does collectstatic do?

   <details><summary>Answer</summary>It copies all CSS and JS files into one folder.</details>

---

This is the finished project. Well done!
