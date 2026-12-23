def code(o):
    S = "config/settings.py"
    o.append("requirements.txt", "whitenoise>=6.7\ngunicorn>=23.0; sys_platform != 'win32'\n")
    text = (o.root / S).read_text()
    import re
    start = text.index("# Quick-start development settings")
    end = text.index("# Application definition")
    o.replace(S, text[start:end], '''# These values come from .env on your computer and from the host's settings online.
DEBUG = os.getenv('DEBUG', 'True') == 'True'

SECRET_KEY = os.getenv('SECRET_KEY', '')
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured('Set SECRET_KEY when DEBUG is False.')
    SECRET_KEY = 'django-insecure-only-for-learning'

# Example: ALLOWED_HOSTS=myapp.example.com,www.example.com
hosts = os.getenv('ALLOWED_HOSTS', '').split(',')
ALLOWED_HOSTS = [host.strip() for host in hosts if host.strip()]
CSRF_TRUSTED_ORIGINS = [f'https://{host}' for host in ALLOWED_HOSTS]


''')
    o.replace(S, "from dotenv import load_dotenv\n", "from django.core.exceptions import ImproperlyConfigured\nfrom dotenv import load_dotenv\n")
    o.replace(S, "    'django.middleware.security.SecurityMiddleware',\n", "    'django.middleware.security.SecurityMiddleware',\n    'whitenoise.middleware.WhiteNoiseMiddleware',\n")
    o.append(S, '''
# Files collected by "python manage.py collectstatic"
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Extra safety when the site is online with HTTPS
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600
''')
    o.write(".env.example", '''
# Copy this file to .env. Never upload .env to GitHub.

# Leave the key empty to use demo mode.
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite

# On your computer keep DEBUG=True. Online set DEBUG=False and fill the other two.
DEBUG=True
SECRET_KEY=
ALLOWED_HOSTS=
''')
    o.write("Procfile", "web: gunicorn config.wsgi\nrelease: python manage.py migrate\n")
    o.write("DEPLOY.md", '''
# Put the project online

These steps work on most Python hosts that support a `Procfile`.

1. Push the project to your own GitHub repository. Check that `.env` is **not** there.
2. Create a web app on your host and connect the repository.
3. Create a new secret key on your computer:

   ```bash
   python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
   ```

4. Add these environment variables on the host:

   | Name | Value |
   |---|---|
   | `DEBUG` | `False` |
   | `SECRET_KEY` | the key from step 3 |
   | `ALLOWED_HOSTS` | your address, for example `myapp.example.com` |
   | `GEMINI_API_KEY` | your key, or leave it out for demo mode |

5. Build command:

   ```bash
   pip install -r requirements.txt && python manage.py collectstatic --noinput
   ```

6. Start command: `gunicorn config.wsgi`
7. If the host does not run the `release` line from the Procfile, run `python manage.py migrate` yourself.
8. Run `python manage.py seed_demo` once.

## Know before you go online

- Many free hosts delete local files on every restart. SQLite data and uploaded resumes will then be lost.
  For real users, use PostgreSQL and cloud file storage.
- Resumes are personal data. Use made-up resumes for a college demo.
''')

LESSON = dict(
    title="Deployment and final demo",
    goal="Make the project safe to put online and prepare your final presentation.",
    outcomes=["Keep settings outside the code", "Serve static files in production", "Give a clear project demo"],
    analogy="Until now you cooked at home. Going online is like opening a restaurant: the same food, but with locks, a licence and a clean kitchen.",
    concepts=[("DEBUG = False", "Hides code details from visitors when an error happens."),
              ("Environment variable", "A setting kept on the server, not in the code."),
              ("Gunicorn and WhiteNoise", "Gunicorn runs Django online. WhiteNoise serves the CSS files.")],
    code=[("config/settings.py", "DEBUG = os.getenv", 7, "Settings from outside", ["Your computer uses easy default values.", "Online, the app refuses to start without a secret key."]),
          ("config/settings.py", "SECURE_PROXY_SSL", 5, "Extra safety online", ["Login cookies travel only over HTTPS.", "This block is inside `if not DEBUG`, so it is off on your computer."]),
          ("Procfile", "web:", 2, "How the host starts the app", ["`web` starts the site.", "`release` updates the database first."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py test", "python manage.py runserver"],
    build=["Install `whitenoise` and `gunicorn`.", "Read `DEBUG`, `SECRET_KEY` and `ALLOWED_HOSTS` from the environment.", "Add WhiteNoise and `STATIC_ROOT`.", "Follow `DEPLOY.md` to go online.", "Prepare the demo: sign up, upload the sample resume, analyze, open the dashboard, open the API.", "Use `final-presentation.pptx` from the main project folder."],
    expected=["The project works on your computer as before", "All 16 tests pass", "With `DEBUG=False` and no secret key, the app shows a clear error and stops"],
    mistakes=[("`DisallowedHost`", "Add your website address to `ALLOWED_HOSTS`."),
              ("No CSS online", "Run `python manage.py collectstatic --noinput`."),
              ("Endless redirect or `https` on your computer", "Set `DEBUG=True` in your local `.env`.")],
    task=["Move secret settings to environment variables.", "Add WhiteNoise, Gunicorn and a Procfile.", "Run all tests one last time.", "Practise a 5-minute demo and present your project."],
    done=["No secret key or API key is in your GitHub repository", "You can show the full flow in 5 minutes"],
    extra="Put the project online and add the link to your resume.",
    quiz=[("Why must DEBUG be False online?", "Error pages would show private code details."),
          ("Where do we keep SECRET_KEY online?", "In the host's environment variables."),
          ("What does collectstatic do?", "It copies all CSS and JS files into one folder.")])
