from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Attempt, Language, Phrase
from .services import ai
from .services.compare import compare, split_words

TEXT = "Good morning, how are you?"


class CompareTests(SimpleTestCase):
    def test_same_words_give_full_score(self):
        self.assertEqual(compare(TEXT, "good morning how are you")["score"], 100)

    def test_missing_word(self):
        result = compare(TEXT, "good morning how you")
        self.assertEqual(result["score"], 80)
        self.assertEqual(result["missed"], ["are"])

    def test_close_and_extra_words(self):
        result = compare("next week", "next weak please")
        statuses = [item["status"] for item in result["words"]]
        self.assertEqual(statuses, ["correct", "close", "extra"])
        self.assertEqual(result["score"], 50)  # 1.5 points for 3 words

    def test_hindi_words_stay_complete(self):
        self.assertEqual(split_words("मेरा नाम आशा है।"), ["मेरा", "नाम", "आशा", "है"])

    def test_nothing_useful_was_said(self):
        self.assertEqual(compare(TEXT, "...")["score"], 0)


@override_settings(GEMINI_API_KEY="")
class TipTests(SimpleTestCase):
    def setUp(self):
        self.phrase = Phrase(text=TEXT, language=Language(name="English"))
        self.result = compare(TEXT, "good morning how you")

    def test_demo_mode_without_key(self):
        text, source = ai.get_tip(self.phrase, self.result)
        self.assertEqual(source, "demo")
        self.assertIn("are", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("speaking.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Open your mouth"}]}
        ]}
        self.assertEqual(ai.get_tip(self.phrase, self.result), ("Open your mouth", "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("speaking.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("speaking.services.ai", "WARNING"):
            self.assertEqual(ai.get_tip(self.phrase, self.result)[1], "demo")


class DemoData:
    """Two users, one sample phrase and one private phrase."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        english = Language.objects.create(name="English", code="en-IN")
        self.sample = Phrase.objects.create(language=english, text=TEXT, meaning="A greeting")
        self.private = Phrase.objects.create(
            language=english, text="My secret phrase", meaning="Private", owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "phrase_list", "phrase_create", "dashboard", "attempt_list"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["phrase_create", "dashboard", "attempt_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_phrase_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("phrase_list")), "My secret phrase")
        for name in ["phrase_detail", "phrase_update", "phrase_delete", "phrase_practice"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_practice_saves_result(self):
        url = reverse("phrase_practice", args=[self.sample.pk])
        response = self.client.post(url, {"said": "good morning how you", "by_voice": "true"}, follow=True)
        self.assertContains(response, "80%")
        attempt = Attempt.objects.get()
        self.assertTrue(attempt.by_voice)
        self.client.force_login(self.ravi)
        response = self.client.get(reverse("attempt_detail", args=[attempt.pk]))
        self.assertEqual(response.status_code, 404)

    def test_search(self):
        response = self.client.get(reverse("phrase_list"), {"q": "greeting"})
        self.assertContains(response, "Good morning")
        self.assertContains(self.client.get(reverse("phrase_list"), {"q": "zebra"}), "No phrases found.")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_saves_attempt(self):
        response = self.client.post("/api/attempts/", {"phrase": self.sample.pk, "said": TEXT})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["score"], 100)

    def test_api_refuses_other_users_phrase(self):
        response = self.client.post("/api/attempts/", {"phrase": self.private.pk, "said": TEXT})
        self.assertEqual(response.status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/phrases/").status_code, 403)
