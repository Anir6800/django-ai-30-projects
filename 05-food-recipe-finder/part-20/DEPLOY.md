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

- Many free hosts delete local files on every restart. SQLite data, including recipes and search history, will then be lost.
  For real users, use PostgreSQL and cloud file storage.
- Diet and allergy details are personal data. Use made-up details for a college demo.
