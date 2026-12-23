import kit
from text import K


def code(o):
    o = K.ops(o)
    o.write("news/tests.py", '''
import json
from unittest.mock import patch

import requests
from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Article, Category, Report
from .services import ai, signs
from .services.rss import FeedError, read_feed
from .services.summary import make_summary

CALM = (
    "The town opened a park on Friday. The park has 40 trees and two gates. The town office said that "
    "the work took six months. The park opens at 6 in the morning. The town will add lights to the park in May."
)
LOUD = (
    "The shocking park is a disaster, and everyone hates it. Obviously the town never listens. "
    "The park has 40 trees and two gates. Sources say the horrible work took six months."
)


def gemini_reply(text):
    return {"steps": [{"type": "model_output", "content": [{"type": "text", "text": text}]}]}


class SignTests(SimpleTestCase):
    def test_signs_have_the_right_kind(self):
        found = {sign["text"].lower(): sign["kind"] for sign in signs.find_signs(LOUD)}
        self.assertEqual(found["shocking"], "emotional")
        self.assertEqual(found["never"], "absolute")
        self.assertEqual(found["obviously"], "one-sided")
        self.assertEqual(found["sources say"], "unnamed")

    def test_calm_story_has_no_signs(self):
        self.assertEqual(signs.find_signs(CALM), [])

    def test_only_whole_words_and_longest_phrase(self):
        self.assertEqual(signs.find_signs("The hateful ruins were neverending."), [])
        self.assertEqual(signs.find_signs("Everyone knows it.")[0]["kind"], "unnamed")

    def test_no_letter_is_lost(self):
        self.assertEqual("".join(piece["text"] for piece in signs.split_signs(LOUD)), LOUD)

    def test_rate_is_fair(self):
        self.assertEqual(signs.signs_per_100_words(2, "word " * 200), 1.0)
        self.assertEqual(signs.signs_per_100_words(0, ""), 0)
        self.assertEqual([signs.level(rate) for rate in [0, 1, 4]], ["Few signs", "Some signs", "Many signs"])


class SummaryTests(SimpleTestCase):
    def test_calm_sentences_come_first(self):
        self.assertEqual(make_summary(LOUD, 1), ["The park has 40 trees and two gates."])
        self.assertEqual(make_summary(""), [])


class FeedTests(SimpleTestCase):
    def test_sample_feed(self):
        text = (settings.BASE_DIR / "samples/sample_feed.xml").read_text()
        stories = read_feed(text)
        self.assertEqual(len(stories), 3)  # the short notice is skipped
        self.assertTrue(stories[1]["text"].startswith("Students are furious about"))

    def test_bad_feeds_are_refused(self):
        bomb = '<!DOCTYPE x [<!ENTITY a "aaa">]><rss><channel/></rss>'
        for text in [bomb, "hello", "<rss><channel></channel></rss>"]:
            with self.subTest(feed=text[:12]), self.assertRaises(FeedError):
                read_feed(text)


@override_settings(GEMINI_API_KEY="test-key")
@patch("news.services.ai.requests.post")
class AiTests(SimpleTestCase):
    def test_no_permission_or_no_key_sends_nothing(self, post):
        self.assertEqual(ai.get_summary(CALM, use_ai=False)[1], "demo")
        with override_settings(GEMINI_API_KEY=""):
            self.assertEqual(ai.get_summary(CALM, use_ai=True)[1], "demo")
        post.assert_not_called()

    def test_gemini_summary_is_read(self, post):
        post.return_value.json.return_value = gemini_reply(json.dumps({"points": ["A park opened."]}))
        self.assertEqual(ai.get_summary(CALM, use_ai=True), (["A park opened."], "gemini"))

    def test_problems_use_demo(self, post):
        for bad in ["not json", "[]", '{"points": [5]}', None]:
            post.return_value.json.return_value = gemini_reply(bad or "")
            post.side_effect = None if bad else requests.ConnectionError
            with self.subTest(answer=bad), self.assertLogs("news.services.ai", "WARNING"):
                self.assertEqual(ai.get_summary(CALM, use_ai=True)[1], "demo")


class DemoData:
    """Two users, one sample article and one private article."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.category = Category.objects.create(name="City")
        self.sample = Article.objects.create(
            category=self.category, title="The loud park", source_name="Sample Paper", text=LOUD)
        self.private = Article.objects.create(
            category=self.category, title="Secret story", source_name="Ravi", text=CALM, owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens_only_after_login(self):
        private = ["article_create", "article_import", "dashboard", "report_list"]
        for name in ["home", "about", "article_list"] + private:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        self.client.logout()
        for name in private:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_data_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("article_list")), "Secret story")
        for name in ["article_detail", "article_update", "article_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)
        response = self.client.post(reverse("article_check", args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)

    def test_report_is_saved_and_private(self):
        url = reverse("article_check", args=[self.sample.pk])
        response = self.client.post(url, follow=True)
        self.assertContains(response, "This shows language signs, not truth.")
        self.assertContains(response, "Demo mode")
        report = Report.objects.get(owner=self.asha)
        self.assertEqual(report.level, "Many signs")
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(reverse("report_detail", args=[report.pk])).status_code, 404)

    def test_html_in_a_story_is_shown_as_text(self):
        self.sample.text = "<script>alert(1)</script> " + LOUD
        self.sample.save()
        url = reverse("article_check", args=[self.sample.pk])
        response = self.client.post(url, follow=True)
        self.assertNotContains(response, "<script>alert(1)")
        self.assertContains(response, "&lt;script&gt;alert(1)")

    def test_import_and_search(self):
        feed = (settings.BASE_DIR / "samples/sample_feed.xml").read_text()
        data = {"category": self.category.pk, "feed": feed}
        for _ in range(2):  # the second import adds nothing
            self.client.post(reverse("article_import"), data)
        self.assertEqual(self.asha.articles.count(), 3)
        response = self.client.get(reverse("article_list"), {"q": "laptops"})
        self.assertContains(response, "Coding club")
        self.assertNotContains(response, "The loud park")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_a_report(self):
        response = self.client.post("/api/reports/", {"article": self.sample.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["level"], "Many signs")
        response = self.client.post("/api/reports/", {"article": self.private.pk})
        self.assertEqual(response.status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/articles/").status_code, 403)
''')
    kit.error_pages(o)


LESSON = K.lesson(kit.L19,
    code=[("news/tests.py", "def test_only_whole_words", 3, "Test the logic", ["`hateful` and `ruins` must not be marked.", "The longer phrase must win over `everyone`."]),
          ("news/tests.py", "def test_html_in_a_story", 7, "Test the safety", ["A story with a script tag is checked.", "The page must show it as text and never run it."]),
          ("news/tests.py", "def test_import_and_search", 6, "Test the full flow", ["The same feed is imported two times.", "Only 3 stories are saved, because repeated ones are skipped."])],
    task=["Write 3 tests for the word lists.", "Test that a DOCTYPE is refused.", "Test that users cannot open each other's reports.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the word pattern, a test fails"],
    extra="Add a test for a story that has only capital letters.")
