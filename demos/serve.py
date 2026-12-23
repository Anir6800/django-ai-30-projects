"""Runs one demo project on a private local port. app.py starts it and reads the port number."""
import os
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from config.wsgi import application  # noqa: E402  (some projects refresh sample dates there)


class Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class Quiet(WSGIRequestHandler):
    def log_message(self, *args):
        pass


server = make_server('127.0.0.1', 0, application, Server, Quiet)
print(server.server_port, flush=True)
server.serve_forever()
