"""Runs manage.py with a fake Gemini, so the browser check can test the full chat without a key.
Usage (inside a project folder): python /path/to/fake_gemini.py runserver 8000"""
import os, sys
sys.path.insert(0, os.getcwd())
os.environ.update(GEMINI_API_KEY="fake", DJANGO_SETTINGS_MODULE="config.settings")
import requests


class Answer:
    def __init__(self, text): self.text = text
    def raise_for_status(self): pass
    def json(self): return {"steps": [{"type": "model_output", "content": [{"type": "text", "text": self.text}]}]}


def post(url, headers=None, json=None, timeout=None, **kw):
    assert url.endswith("/v1beta/interactions") and headers["x-goog-api-key"] == "fake" and json["store"] is False
    turns = json["input"]
    if not isinstance(turns, list) or "system_instruction" not in json:
        raise requests.ConnectionError("only the chat is faked")
    if "break" in turns[-1]["content"][0]["text"]: raise requests.ConnectionError("test")
    return Answer(f"FAKE turns={len(turns)} data={'My saved data' in turns[-1]['content'][0]['text']} <b>plain</b>")


requests.post = post
from django.core.management import execute_from_command_line
execute_from_command_line(["manage.py", *sys.argv[1:]])
