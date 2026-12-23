"""One website for all demo projects.

/                 the list of projects
/01-some-name/    project 1, and so on

Every project is its own Django project, so each one runs in its own small process.
A process starts on the first visit. Only the last MAX_RUNNING projects stay in memory.
"""
import hashlib
import hmac
import http.client
import json
import os
import subprocess
import sys
import threading
import time
from html import escape
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
SITES = {s['folder']: s for s in json.loads((HERE / 'sites.json').read_text())}
TMP = Path(os.getenv('DEMO_TMP', '/tmp'))
MAX_RUNNING = 10
SKIP = {'connection', 'keep-alive', 'transfer-encoding', 'server', 'date'}

running = {}  # folder -> {'process', 'port', 'used', 'busy'}
lock = threading.Lock()
start_locks = {folder: threading.Lock() for folder in SITES}


def start(folder):
    key = os.environ['SECRET_KEY']  # no key, no site
    own_tmp = TMP / folder
    own_tmp.mkdir(parents=True, exist_ok=True)
    env = {
        **os.environ,
        'SECRET_KEY': hmac.new(key.encode(), folder.encode(), hashlib.sha256).hexdigest(),
        'DEMO_PREFIX': '/' + folder,
        'DEMO_TMP': str(own_tmp),
        'PYTHONPATH': os.pathsep.join([str(HERE / folder), *[p for p in sys.path if p]]),
        'PYTHONDONTWRITEBYTECODE': '1',
    }
    process = subprocess.Popen([sys.executable, str(HERE / 'serve.py')], cwd=HERE / folder, env=env, stdout=subprocess.PIPE)
    line = process.stdout.readline()
    if not line:
        raise RuntimeError(f'{folder} did not start')
    return {'process': process, 'port': int(line), 'used': time.time(), 'busy': 0}


def take(folder):
    """Return the running project (start it if needed) and mark it as busy."""
    with start_locks[folder]:
        with lock:
            site = running.get(folder)
            if site and site['process'].poll() is None:
                site['busy'] += 1
                site['used'] = time.time()
                return site
        site = start(folder)
        site['busy'] = 1
        with lock:
            running[folder] = site
            idle = sorted((s['used'], f) for f, s in running.items() if not s['busy'])
            for _, old in idle[:max(0, len(running) - MAX_RUNNING)]:
                running.pop(old)['process'].terminate()
        return site


def forward(folder, path, environ):
    headers = {k[5:].replace('_', '-').title(): v for k, v in environ.items() if k.startswith('HTTP_')}
    headers['Connection'] = 'close'
    if environ.get('CONTENT_TYPE'):
        headers['Content-Type'] = environ['CONTENT_TYPE']
    size = int(environ.get('CONTENT_LENGTH') or 0)
    body = environ['wsgi.input'].read(size) if size else None
    url = quote(path.encode('latin-1')) + ('?' + environ['QUERY_STRING'] if environ.get('QUERY_STRING') else '')
    site = take(folder)
    try:
        connection = http.client.HTTPConnection('127.0.0.1', site['port'], timeout=55)
        connection.request(environ['REQUEST_METHOD'], url, body, headers)
        answer = connection.getresponse()
        data = answer.read()
        connection.close()
    finally:
        with lock:
            site['busy'] -= 1
    return f'{answer.status} {answer.reason}', [(k, v) for k, v in answer.getheaders() if k.lower() not in SKIP], data


PAGE = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>30 Django AI Projects</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
  <main class="container py-5">
    <h1 class="fw-bold">%(title)s</h1>
    <p class="text-secondary">%(text)s</p>
    <div class="row g-3">%(cards)s</div>
  </main>
</body>
</html>'''
CARD = '''
      <div class="col-md-6 col-lg-4"><div class="card h-100"><div class="card-body">
        <div class="text-secondary small">Project %(number)s</div>
        <h2 class="h5"><a class="stretched-link text-decoration-none" href="/%(folder)s/">%(name)s</a></h2>
        <p class="mb-0 small">%(tagline)s</p>
      </div></div></div>'''


def page(title, text, cards=''):
    return PAGE % {'title': title, 'text': text, 'cards': cards}


def app(environ, start_response):
    path = environ.get('PATH_INFO') or '/'
    folder, slash, rest = path[1:].partition('/')
    html = [('Content-Type', 'text/html; charset=utf-8')]
    if path == '/':
        cards = ''.join(CARD % {k: escape(str(v)) for k, v in s.items()} for s in SITES.values())
        text = ('Open any project and log in with <strong>demo</strong> / <strong>demo-pass-123</strong>. '
                'Everyone shares this account and data resets often, so never enter real personal details.')
        status, headers, data = '200 OK', html, page('30 Django AI Projects', text, cards).encode()
    elif folder not in SITES:
        status, headers, data = '404 Not Found', html, page('Page not found', '<a href="/">See all projects</a>').encode()
    elif not slash:
        status, headers, data = '308 Permanent Redirect', [('Location', f'/{folder}/')], b''
    else:
        try:
            status, headers, data = forward(folder, '/' + rest, environ)
        except Exception as error:
            print(f'{folder}: {error!r}', file=sys.stderr, flush=True)
            text = 'Please try again in a minute. <a href="/">See all projects</a>'
            status, headers, data = '502 Bad Gateway', html, page('This project did not answer', text).encode()
    if not any(k.lower() == 'content-length' for k, _ in headers) and not status.startswith(('204', '304')):
        headers = [*headers, ('Content-Length', str(len(data)))]
    start_response(status, headers)
    return [data]
