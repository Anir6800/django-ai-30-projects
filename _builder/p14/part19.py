from common import *


def code(o):
    o.write("writer/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Draft, Rewrite
from .services import ai
from .services.counter import count_text
from .services.diff import compare_words
from .services.grammar import fix_grammar
from .services.tone import change_tone

WRONG = "hi sir, i will  submit the the report on monday"
RIGHT = "Hi sir, I will submit the report on Monday."


class GrammarTests(SimpleTestCase):
    def test_common_mistakes_are_fixed(self):
        text, changes = fix_grammar(WRONG)
        self.assertEqual(text, RIGHT)
        self.assertIn({"name": "Double word", "before": "the the", "after": "the"}, changes)

    def test_correct_text_stays_the_same(self):
        others = ["She said that that book is new, i.e. unread.", "It costs 2,500 rupees."]
        for text in [RIGHT, *others]:
            self.assertEqual(fix_grammar(text), (text, []))

    def test_words_inside_other_words_are_safe(self):
        text = "The image is important."  # "im" is inside both words
        self.assertEqual(fix_grammar(text)[0], text)

    def test_tones(self):
        self.assertEqual(change_tone("Hi, I can't come.", "formal")[0], "Hello, I cannot come.")
        self.assertEqual(change_tone("I cannot come.", "friendly")[0], "I can't come.")
        self.assertEqual(change_tone("In order to utilize it.", "simple")[0], "To use it.")

    def test_count(self):
        count = count_text("I like tea. Do you?")
        self.assertEqual((count["words"], count["sentences"]), (5, 2))

    def test_compare_words(self):
        kinds = [piece["kind"] for piece in compare_words("I has a pen", "I have a pen")]
        self.assertEqual(kinds, ["same", "old", "new", "same"])


@override_settings(GEMINI_API_KEY="test-key")
class RewriteTests(SimpleTestCase):
    @override_settings(GEMINI_API_KEY="")
    def test_demo_mode_without_key(self):
        self.assertEqual(ai.rewrite_text(WRONG, "formal", "Demo text"), ("Demo text", "demo"))

    @patch("writer.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Dear Sir"}]}
        ]}
        self.assertEqual(ai.rewrite_text(WRONG, "formal", "Demo text"), ("Dear Sir", "gemini"))

    @patch("writer.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("writer.services.ai", "WARNING"):
            self.assertEqual(ai.rewrite_text(WRONG, "formal", "Demo text")[1], "demo")


class DemoData:
    """Two users, one sample draft and one private draft for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.sample = Draft.objects.create(title="Report note", text=WRONG)
        self.private = Draft.objects.create(title="Secret letter", text=WRONG, owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "draft_list", "draft_create", "rewrite_draft",
                     "rewrite_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["draft_create", "rewrite_draft", "rewrite_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_draft_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("draft_list")), "Secret letter")
        for name in ["draft_detail", "draft_update", "draft_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_rewrite_is_saved_and_private(self):
        response = self.client.post(reverse("rewrite_draft"), {"draft": self.sample.pk}, follow=True)
        self.assertContains(response, "Hello Sir, I will submit the report on Monday.")
        self.assertContains(response, "Demo mode")
        self.client.force_login(self.ravi)
        page = reverse("rewrite_detail", args=[Rewrite.objects.get().pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_wrong_input_is_refused(self):
        data = {"title": "Bad", "tone": "formal", "text": "word " * 700}
        self.assertContains(self.client.post(reverse("draft_create"), data), "under 3000 characters")
        data["text"] = "Too short"
        self.assertContains(self.client.post(reverse("draft_create"), data), "at least 3 words")
        self.assertEqual(Draft.objects.count(), 2)

    def test_html_is_shown_as_text(self):
        self.sample.text = "<script>alert(1)</script> is not a good idea"
        self.sample.save()
        response = self.client.post(reverse("rewrite_draft"), {"draft": self.sample.pk}, follow=True)
        self.assertNotContains(response, "<script>alert(1)")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_rewrite(self):
        response = self.client.post("/api/rewrites/", {"draft": self.sample.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["original"], WRONG)

    def test_api_rules(self):
        """Another user's draft cannot be used, and guests see nothing."""
        response = self.client.post("/api/rewrites/", {"draft": self.private.pk})
        self.assertEqual(response.status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/drafts/").status_code, 403)
''')
    error_pages(o)


LESSON = lesson19("grammar rules",
    code=[("writer/tests.py", "def test_common_mistakes_are_fixed", 4, "Test the logic", ["One wrong sentence checks six rules at once.", "The second line checks that the change was written down."]),
          ("writer/tests.py", "def test_correct_text_stays_the_same", 4, "Test that good text is safe", ["A rule that changes correct English is worse than no rule.", "The second value is an empty list, so there are no changes."]),
          ("writer/tests.py", "def test_other_users_draft_is_hidden", 5, "Test the security", ["Asha must not see Ravi's private draft.", "The list, detail, edit and delete pages are all checked."])],
    extra="Add a test for one common mistake that you added to the list.")
code, LESSON = part(code, LESSON)
