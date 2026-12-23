"""Makes demos/NN: the finished project plus what a free public demo host needs.

Usage: python demo.py p01     (needs pNN/demo_seed.py, which adds the demo user's sample data)
The demo database is copied to /tmp when the host starts, so visitors' changes disappear after a while.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; REPO = HERE.parent
SETTINGS = '''

# ---------- Public demo only ----------
import shutil

DEBUG = False
if not os.getenv('SECRET_KEY'):
    raise ImproperlyConfigured('The public demo needs SECRET_KEY.')
ALLOWED_HOSTS = ['.vercel.app', 'localhost', '127.0.0.1']
CSRF_TRUSTED_ORIGINS = ['https://*.vercel.app']
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = bool(os.getenv('VERCEL'))
SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'
WHITENOISE_USE_FINDERS = True
# On the shared website every project lives under its own path, such as /01-resume-skill-gap-analyzer/
PREFIX = os.getenv('DEMO_PREFIX', '')
FORCE_SCRIPT_NAME = PREFIX or None
SESSION_COOKIE_PATH = CSRF_COOKIE_PATH = PREFIX + '/'
STATIC_URL = PREFIX + '/static/'
TMP = Path(os.getenv('DEMO_TMP', '/tmp'))
MEDIA_ROOT = TMP / 'media'
DEMO_DB = TMP / 'demo.sqlite3'
if not DEMO_DB.exists():
    shutil.copy(BASE_DIR / 'demo.sqlite3', DEMO_DB)
    DEMO_DB.chmod(0o600)
DATABASES['default']['NAME'] = DEMO_DB
'''
BANNER = '''  <div class="text-center small py-2 px-3" style="background:#fef3c7;color:#78350f">
    <a href="/">All projects</a> | Demo site. Login: <strong>demo</strong> / <strong>demo-pass-123</strong>.
    Everyone shares this account and data resets often, so never enter real personal details.
  </div>
'''


def main(pid):
    meta = json.loads((HERE / pid / "meta.json").read_text())
    out = REPO / "demos" / meta["folder"]
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(REPO / meta["folder"] / f"part-{meta['parts']:02d}", out,
                    ignore=shutil.ignore_patterns("*.pptx", "TASK.txt", "screenshot.png", "README.md", "DEPLOY.md", "Procfile", "__pycache__"))
    env = {**os.environ, "DEBUG": "True", "GEMINI_API_KEY": "", "PYTHONDONTWRITEBYTECODE": "1"}
    run = lambda *a, **k: subprocess.run([sys.executable, "manage.py", *a], cwd=out, env=env, check=True, **k)
    run("migrate", "-v", "0"); run("seed_demo")
    run("shell", "-v", "0", "-c", (HERE / pid / "demo_seed.py").read_text())
    (out / "db.sqlite3").rename(out / "demo.sqlite3")
    if (out / "media").exists():  # files that belong to the sample data
        (out / "media").rename(out / "demo_media")
    s = out / "config/settings.py"
    extra = SETTINGS + ("if not MEDIA_ROOT.exists():\n    shutil.copytree(BASE_DIR / 'demo_media', MEDIA_ROOT)\n" if (out / "demo_media").exists() else "")
    s.write_text(s.read_text() + extra)
    base = next(out.glob("*/templates/*/base.html")); t = base.read_text()
    i = t.index("<body>") + len("<body>\n"); base.write_text(t[:i] + BANNER + t[i:])
    # Only the main site in demos/ goes online, so a push must not build this folder on its own
    (out / "vercel.json").write_text('{ "$schema": "https://openapi.vercel.sh/vercel.json", "git": { "deploymentEnabled": false } }\n')
    print("demo ready:", out)


main(sys.argv[1])
