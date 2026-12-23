from common import *


def code(o):
    o.write("codehelper/tests.py", '''
import tempfile
from pathlib import Path
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Report, Snippet
from .services import ai
from .services.checker import check_code, health_score

GOOD = "def add(a, b):\\n    return a + b\\n\\n\\nprint(add(2, 3))\\n"
BROKEN = "def add(a, b)\\n    return a + b\\n"
LOOP = "while True:\\n    print('hello')\\n"


def names(code):
    return [problem["name"] for problem in check_code(code)[1]]


class CheckerTests(SimpleTestCase):
    def test_good_code_has_no_problems(self):
        self.assertEqual(names(GOOD), [])
        self.assertEqual(health_score([]), 100)

    def test_syntax_error_has_line_number(self):
        tree, problems = check_code("x = 1\\n" + BROKEN)
        self.assertIsNone(tree)
        self.assertEqual(problems[0]["line"], 2)
        self.assertIn("colon", problems[0]["fix"])

    def test_typing_mistake_gets_a_suggestion(self):
        problem = check_code("total = 5\\nprint(totl)")[1][0]
        self.assertEqual((problem["name"], problem["line"]), ("Unknown name", 2))
        self.assertIn("total", problem["fix"])

    def test_endless_loop(self):
        self.assertIn("Loop never ends", names(LOOP))
        self.assertEqual(names(LOOP + "    break\\n"), [])

    def test_common_mistakes(self):
        code = "import math\\ndef f(x=[]):\\n    try:\\n        return x\\n    except:\\n        return 1\\n"
        for name in ["Unused import", "Shared default value", "Empty except"]:
            self.assertIn(name, names(code))

    def test_code_is_never_run(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "danger.txt"
            tree, problems = check_code(f"open({str(target)!r}, 'w').write('bad')")
            ai.demo_explanation(tree)
            self.assertFalse(target.exists())

    def test_strange_code_does_not_crash(self):
        for code in ["(" * 9000, "-" * 9000 + "1", "x" + ".a" * 4900, "1" + "+1" * 4900, "\\ud800", ""]:
            tree, problems = check_code(code)
            self.assertTrue(ai.demo_explanation(tree))


@override_settings(GEMINI_API_KEY="test-key")
class ExplanationTests(SimpleTestCase):
    @override_settings(GEMINI_API_KEY="")
    def test_demo_mode_explains_lines(self):
        text, source = ai.get_explanation(GOOD, *check_code(GOOD))
        self.assertEqual(source, "demo")
        self.assertIn("Line 1: creates the function add with a, b.", text)

    @patch("codehelper.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "It adds"}]}
        ]}
        self.assertEqual(ai.get_explanation(GOOD, *check_code(GOOD)), ("It adds", "gemini"))

    @patch("codehelper.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("codehelper.services.ai", "WARNING"):
            self.assertEqual(ai.get_explanation(GOOD, *check_code(GOOD))[1], "demo")


class DemoData:
    """Two users, one sample snippet and one private snippet for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.sample = Snippet.objects.create(title="Add numbers", code=BROKEN)
        self.private = Snippet.objects.create(title="Secret code", code=GOOD, owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "snippet_list", "snippet_create", "check_snippet",
                     "report_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["snippet_create", "check_snippet", "report_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_snippet_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("snippet_list")), "Secret code")
        for name in ["snippet_detail", "snippet_update", "snippet_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_report_is_saved_and_private(self):
        data = {"snippet": self.sample.pk}
        response = self.client.post(reverse("check_snippet"), data, follow=True)
        self.assertContains(response, "Syntax error")
        self.assertContains(response, "Demo mode")
        self.client.force_login(self.ravi)
        page = reverse("report_detail", args=[Report.objects.get().pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_long_code_is_refused(self):
        for code in ["x = 1\\n" * 301, "x" * 10001]:
            data = {"title": "Too long", "code": code}
            response = self.client.post(reverse("snippet_create"), data)
            self.assertContains(response, "Keep it under")
        self.assertEqual(Snippet.objects.count(), 2)

    def test_html_in_code_is_only_text(self):
        bad = Snippet.objects.create(
            title="HTML", code="</textarea><script>alert(1)</script>", owner=self.asha)
        response = self.client.get(reverse("snippet_detail", args=[bad.pk]))
        self.assertNotContains(response, "<script>alert(1)")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_report(self):
        response = self.client.post("/api/reports/", {"snippet": self.sample.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["score"], 60)

    def test_api_rules(self):
        """Another user's snippet cannot be checked, and guests see nothing."""
        response = self.client.post("/api/reports/", {"snippet": self.private.pk})
        self.assertEqual(response.status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/snippets/").status_code, 403)
''')
    error_pages(o)


LESSON = lesson19("checker",
    code=[("codehelper/tests.py", "def test_syntax_error_has_line_number", 5, "Test the logic", ["The missing colon is on line 2, because we added one line above.", "The fix must talk about the colon."]),
          ("codehelper/tests.py", "def test_code_is_never_run", 6, "Test the most important rule", ["The code tries to create a file.", "The file must not exist, because we only read the code."]),
          ("codehelper/tests.py", "def test_other_users_snippet_is_hidden", 5, "Test the security", ["Asha must not see Ravi's private snippet.", "The list, detail, edit and delete pages are all checked."])],
    extra="Add a test for the tip about == None.")
code, LESSON = part(code, LESSON)
