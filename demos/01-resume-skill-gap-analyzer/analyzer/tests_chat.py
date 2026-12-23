"""Tests for the AI chat. A fake Gemini answers, so no key and no internet are needed."""
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from .services import chat

ANSWER = {"steps": [{"type": "model_output", "content": [{"type": "text", "text": "Hello from the test"}]}]}
POST = "analyzer.services.chat.requests.post"


class ChatTests(TestCase):
    def setUp(self):
        self.asha = User.objects.create_user("asha", password="learn-django-42")
        self.ravi = User.objects.create_user("ravi", password="learn-django-42")
        self.client.force_login(self.asha)

    def send(self, question="What can you do?", **extra):
        return self.client.post("/chat/send/", {"question": question, **extra})

    def test_button_is_on_every_page(self):
        for url in ["/", "/about/", "/how-we-use-ai/", "/dashboard/"]:
            self.assertContains(self.client.get(url), "chat-button")

    @override_settings(GEMINI_API_KEY="")
    def test_no_key(self):
        self.assertContains(self.client.get("/"), "Add a key to use chat")
        self.assertEqual(self.send().json()["error"], "Add a key to use chat.")

    def test_guest_cannot_chat(self):
        self.client.logout()
        self.assertEqual(self.send().status_code, 401)
        self.assertContains(self.client.get("/"), "to chat.")

    @override_settings(GEMINI_API_KEY="test-key")
    def test_answer_is_saved(self):
        with patch(POST) as post:
            post.return_value.json.return_value = ANSWER
            self.assertEqual(self.send().json()["answer"], "Hello from the test")
        self.assertEqual(len(self.client.get("/chat/").json()["messages"]), 1)
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get("/chat/").json()["messages"], [])

    @override_settings(GEMINI_API_KEY="test-key")
    def test_saved_data_needs_permission(self):
        with patch(POST) as post, patch("analyzer.services.chat.my_facts", return_value="PRIVATE FACT"):
            post.return_value.json.return_value = ANSWER
            self.send()
            self.assertNotIn("PRIVATE FACT", str(post.call_args))
            self.send(share="yes")
            self.assertIn("PRIVATE FACT", str(post.call_args))

    @override_settings(GEMINI_API_KEY="test-key")
    def test_daily_limit(self):
        with patch(POST) as post, patch.object(chat, "DAILY_LIMIT", 1):
            post.return_value.json.return_value = ANSWER
            self.send()
            self.client.post("/chat/clear/")  # clearing the chat must not give new messages
            self.assertIn("tomorrow", self.send().json()["error"])
            self.assertEqual(post.call_count, 1)

    @override_settings(GEMINI_API_KEY="test-key")
    def test_no_internet(self):
        with patch(POST, side_effect=requests.ConnectionError):
            self.assertIn("try again", self.send().json()["error"])

    def test_long_question_is_refused(self):
        self.assertEqual(self.send("a" * 501).status_code, 400)

    def test_my_facts_works_without_data(self):
        self.assertIsInstance(chat.my_facts(self.asha), str)
