from common import *


def code(o):
    o.write("reviews/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Check, Review
from .services import ai
from .services.model import load_model, predict
from .services.rules import find_signs
from .services.similarity import most_similar

NORMAL = "The lid is a bit tight, but it keeps tea warm for five hours."
LOUD = "BEST KETTLE EVER!!! Buy now! Must buy!"


def names(text, rating=4, others=()):
    return [sign["name"] for sign in find_signs(text, rating, others)]


class RuleTests(SimpleTestCase):
    def test_normal_review_has_no_signs(self):
        self.assertEqual(names(NORMAL), [])

    def test_loud_review_has_many_signs(self):
        found = names(LOUD, rating=5)
        for name in ["Many capital words", "Many ! marks", "Sales words"]:
            self.assertIn(name, found)

    def test_copied_text_is_found(self):
        self.assertIn("Copied text", names(NORMAL, others=[NORMAL.replace("tea", "milk")]))
        self.assertGreater(most_similar(NORMAL, [NORMAL])[0], 0.99)

    def test_rating_that_does_not_fit(self):
        self.assertIn("Rating does not fit", names("Worst zip. It broke in one week.", rating=5))


class ModelTests(SimpleTestCase):
    def test_model_separates_easy_examples(self):
        self.assertGreater(predict("Best product, best price, best seller, must buy now"), 50)
        self.assertLess(predict("It worked for four months and then the charger stopped"), 50)

    def test_accuracy_is_from_new_samples(self):
        model = load_model()
        self.assertGreaterEqual(model["tested_on"], 20)
        self.assertEqual(model["accuracy"], round(100 * model["correct"] / model["tested_on"]))


@override_settings(GEMINI_API_KEY="test-key")
class OpinionTests(SimpleTestCase):
    review = Review(product="Kettle", rating=5, text=LOUD)

    @override_settings(GEMINI_API_KEY="")
    def test_demo_mode_without_key(self):
        text, source = ai.get_opinion(self.review, find_signs(LOUD, 5, []))
        self.assertEqual(source, "demo")
        self.assertIn("sales words", text)

    @patch("reviews.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Read more reviews"}]}
        ]}
        self.assertEqual(ai.get_opinion(self.review, []), ("Read more reviews", "gemini"))

    @patch("reviews.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("reviews.services.ai", "WARNING"):
            self.assertEqual(ai.get_opinion(self.review, [])[1], "demo")


class DemoData:
    """Two users, one sample review and one private review for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.sample = Review.objects.create(product="Kettle", rating=5, text=LOUD)
        self.private = Review.objects.create(
            product="Secret Lamp", rating=4, text=NORMAL, owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def upload(self, content, name="reviews.csv"):
        file = SimpleUploadedFile(name, content)
        return self.client.post(reverse("review_import"), {"file": file}, follow=True)

    def test_every_page_opens(self):
        for name in ["home", "about", "review_list", "review_create", "review_import",
                     "check_review", "check_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["review_create", "review_import", "check_review", "check_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_review_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("review_list")), "Secret Lamp")
        for name in ["review_detail", "review_update", "review_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_check_is_saved_and_private(self):
        response = self.client.post(reverse("check_review"), {"review": self.sample.pk}, follow=True)
        self.assertContains(response, "Sales words")
        self.assertContains(response, "Demo mode")
        self.client.force_login(self.ravi)
        page = reverse("check_detail", args=[Check.objects.get().pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_csv_import(self):
        good = b"product,rating,text\\nPen,4,Ink dries fast on thin paper\\n"
        self.assertContains(self.upload(good), "1 reviews imported.")
        self.assertEqual(Review.objects.filter(owner=self.asha).count(), 1)

    def test_bad_files_are_refused(self):
        bad_rating = b"product,rating,text\\nPen,9,Ink dries fast on thin paper\\n"
        self.assertContains(self.upload(bad_rating), "the rating must be 1, 2, 3, 4 or 5")
        self.assertContains(self.upload(b"name,stars\\nPen,4\\n"), "must have the columns")
        photo = self.upload(b"\\xff\\xd8\\xff", "photo.jpg")
        self.assertContains(photo, "Please choose a CSV file.")
        self.assertEqual(Review.objects.filter(owner=self.asha).count(), 0)


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_check(self):
        response = self.client.post("/api/checks/", {"review": self.sample.pk})
        self.assertEqual(response.status_code, 201)
        self.assertGreaterEqual(response.json()["score"], 60)

    def test_api_rules(self):
        """Another user's review cannot be checked, and guests see nothing."""
        response = self.client.post("/api/checks/", {"review": self.private.pk})
        self.assertEqual(response.status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/reviews/").status_code, 403)
''')
    error_pages(o)


LESSON = lesson19("rules",
    code=[("reviews/tests.py", "def test_loud_review_has_many_signs", 4, "Test the logic", ["The name says what must be true.", "The test looks for three signs in one loud review."]),
          ("reviews/tests.py", "def test_other_users_review_is_hidden", 5, "Test the security", ["Asha must not see Ravi's private review.", "The list, detail, edit and delete pages are all checked."]),
          ("reviews/tests.py", "def test_bad_files_are_refused", 7, "Test wrong files", ["A wrong rating, wrong columns and a photo are all refused.", "The last line checks that nothing was saved."])],
    extra="Add a test for deleting a check.")
code, LESSON = part(code, LESSON)
