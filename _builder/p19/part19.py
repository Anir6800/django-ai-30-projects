import kit
from text import K


def code(o):
    o = K.ops(o)
    o.write("docs/tests.py", '''
import json
import tempfile
from unittest.mock import patch

import requests
from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Category, Document, Summary
from .services import ai
from .services.reader import MAX_SIZE, ReadError, read_document
from .services.summary import make_summary

TEXT = (
    "Bees are important for farms. Bees carry pollen from one flower to another flower. "
    "This work is called pollination, and many fruit plants need pollination. "
    "A colony of bees has one queen and thousands of workers. Workers collect pollen and nectar from flowers. "
    "Bees change nectar into honey and store honey in the hive. Some farm chemicals hurt bees. "
    "Farmers can help bees when they plant flowers near the farm and use fewer chemicals."
)
GOOD_SUMMARY = {
    "points": ["Bees help farms by carrying pollen."],
    "keywords": ["bees", "pollen"],
    "questions": [{"question": "Who carries pollen?", "answer": "Bees."}],
}


def sample_file(ending):
    path = settings.BASE_DIR / "samples" / f"sample_document.{ending}"
    return SimpleUploadedFile(path.name, path.read_bytes())


def gemini_reply(text):
    return {"steps": [{"type": "model_output", "content": [{"type": "text", "text": text}]}]}


class ReaderTests(SimpleTestCase):
    def test_all_three_types_give_the_same_words(self):
        endings = ["pdf", "docx", "txt"]
        texts = [read_document(sample_file(ending)).split() for ending in endings]
        self.assertEqual(texts[0], texts[1])
        self.assertEqual(texts[1], texts[2])

    def test_bad_files_are_refused(self):
        bad = [("photo.pdf", b"not a pdf"), ("photo.docx", b"not a zip"), ("app.exe", b"MZ"),
               ("short.txt", b"Only four words here"), ("big.txt", b"a " * MAX_SIZE)]
        for name, data in bad:
            with self.subTest(file=name), self.assertRaises(ReadError):
                read_document(SimpleUploadedFile(name, data))


class SummaryTests(SimpleTestCase):
    def test_summary_uses_real_sentences(self):
        for length, count in [("short", 3), ("medium", 5)]:
            points = make_summary(TEXT, length)["points"]
            self.assertEqual(len(points), count)
            for sentence in points:
                self.assertIn(sentence, TEXT)

    def test_keywords_and_questions(self):
        result = make_summary(TEXT)
        self.assertEqual(result["keywords"][0], "bees")
        self.assertNotIn("this", result["keywords"])
        self.assertEqual(len(result["questions"]), 4)
        self.assertIn(result["questions"][0]["answer"], TEXT)

    def test_strange_text_does_not_crash(self):
        for text in ["Hello.", "no full stop " * 30, "12345 !!! ???"]:
            self.assertTrue(make_summary(text)["points"])


@override_settings(GEMINI_API_KEY="test-key")
@patch("docs.services.ai.requests.post")
class AiTests(SimpleTestCase):
    def test_no_permission_means_nothing_is_sent(self, post):
        self.assertEqual(ai.get_summary(TEXT, "short", use_ai=False)[1], "demo")
        post.assert_not_called()

    def test_no_key_uses_demo(self, post):
        with override_settings(GEMINI_API_KEY=""):
            self.assertEqual(ai.get_summary(TEXT, "short", use_ai=True)[1], "demo")
        post.assert_not_called()

    def test_gemini_summary_is_read(self, post):
        post.return_value.json.return_value = gemini_reply(json.dumps(GOOD_SUMMARY))
        self.assertEqual(ai.get_summary(TEXT, "short", use_ai=True), (GOOD_SUMMARY, "gemini"))

    def test_problems_use_demo(self, post):
        for bad in ["not json", "[]", '{"points": []}', None]:
            post.return_value.json.return_value = gemini_reply(bad or "")
            post.side_effect = None if bad else requests.ConnectionError
            with self.subTest(answer=bad), self.assertLogs("docs.services.ai", "WARNING"):
                self.assertEqual(ai.get_summary(TEXT, "short", use_ai=True)[1], "demo")


class DemoData:
    """Two users, one sample document and one private document."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        temporary = override_settings(MEDIA_ROOT=folder.name)
        temporary.enable()
        self.addCleanup(temporary.disable)
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.category = Category.objects.create(name="Farming")
        self.sample = Document.objects.create(category=self.category, title="About bees", text=TEXT)
        self.private = Document.objects.create(
            category=self.category, title="Secret plan", text=TEXT, owner=self.ravi)
        self.client.force_login(self.asha)

    def upload(self, file):
        data = {"title": "My file", "category": self.category.pk, "file": file}
        return self.client.post(reverse("document_upload"), data, follow=True)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "document_list", "document_create", "document_upload", "dashboard", "summary_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["document_create", "document_upload", "dashboard", "summary_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_data_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("document_list")), "Secret plan")
        for name in ["document_detail", "document_update", "document_delete", "document_file"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_uploaded_file_is_private(self):
        self.assertContains(self.upload(sample_file("pdf")), "Rainwater harvesting means")
        url = reverse("document_file", args=[Document.objects.get(title="My file").pk])
        response = self.client.get(url)
        self.assertEqual(b"".join(response.streaming_content)[:4], b"%PDF")
        response.close()
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_summary_is_saved(self):
        url = reverse("document_summary", args=[self.sample.pk])
        response = self.client.post(url, {"length": "short"}, follow=True)
        self.assertContains(response, "Demo mode")
        summary = Summary.objects.get(owner=self.asha)
        self.assertEqual(len(summary.points), 3)
        self.assertLess(summary.words_after, summary.words_before)
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(reverse("summary_detail", args=[summary.pk])).status_code, 404)

    def test_search(self):
        response = self.client.get(reverse("document_list"), {"q": "pollination"})
        self.assertContains(response, "About bees")
        self.assertContains(self.client.get(reverse("document_list"), {"q": "cricket"}), "No documents found.")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_a_summary(self):
        response = self.client.post("/api/summaries/", {"document": self.sample.pk, "length": "short"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["source"], "demo")
        for bad in [{"document": self.private.pk}, {"document": self.sample.pk, "length": "tiny"}]:
            self.assertEqual(self.client.post("/api/summaries/", bad).status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/documents/").status_code, 403)
''')
    kit.error_pages(o)


LESSON = K.lesson(kit.L19,
    code=[("docs/tests.py", "def test_all_three_types", 5, "Test the reader", ["PDF, Word and text versions of one document are read.", "All three must give the same words."]),
          ("docs/tests.py", "def test_no_permission", 3, "Test the promise", ["We promised to send nothing without a tick.", "`assert_not_called` proves that no request was made."]),
          ("docs/tests.py", "def test_uploaded_file_is_private", 8, "Test the security", ["Asha uploads a PDF and can download it.", "Ravi knows the address but still gets a 404."])],
    task=["Write 3 tests for the summary logic.", "Test that damaged files are refused.", "Test that users cannot open each other's files.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the summary logic, a test fails"],
    extra="Add a test for deleting a document and its file.")
