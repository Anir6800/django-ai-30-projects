from common import *


def code(o):
    o.write("mailhelper/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core import mail
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import EmailTemplate, ReceivedEmail, Reply
from .services import ai
from .services.intent import detect_intent
from .services.template_reply import fill, template_reply

BODY = 'Thank you for "{topic}".\\n\\n{points}\\n\\nSee you soon.'


def new_email(**changes):
    values = {"sender_name": "Ms. Joshi", "subject": "Re: Project meeting", "tone": "formal",
              "body": "Can we meet on Thursday?", "key_points": "I can come", "length": "normal"}
    return ReceivedEmail(**{**values, **changes})


class IntentTests(SimpleTestCase):
    def test_kinds_of_email(self):
        examples = [
            ("Broken tap", "Nobody came to repair it.", "complaint"),
            ("Project meeting", "Are you free on Thursday?", "meeting"),
            ("Python exam", "Which chapters are important? Thank you.", "question"),
            ("Sunday", "The sky is blue.", "other"),
        ]
        for subject, body, intent in examples:
            with self.subTest(subject=subject):
                self.assertEqual(detect_intent(subject, body)["intent"], intent)

    def test_only_full_words_count(self):
        self.assertEqual(detect_intent("Show", "I show it.")["words"], [])  # "how" is inside "show"


class TemplateReplyTests(SimpleTestCase):
    def test_formal_reply(self):
        subject, text = template_reply(new_email(), BODY, "Asha")
        self.assertEqual(subject, "Re: Project meeting")
        self.assertEqual(text, "Dear Ms. Joshi,\\n\\nThank you for \\"Project meeting\\".\\n\\n"
                               "I can come.\\n\\nSee you soon.\\n\\nYours sincerely,\\nAsha")

    def test_short_reply_keeps_the_points(self):
        text = template_reply(new_email(length="short", key_points="one\\ntwo"), BODY, "Asha")[1]
        self.assertIn("- One.\\n- Two.", text)
        self.assertNotIn("See you soon", text)

    def test_tone_changes_the_reply(self):
        self.assertIn("Hi Ms. Joshi,", template_reply(new_email(tone="friendly"), BODY, "Asha")[1])
        self.assertIn("I am sorry", template_reply(new_email(tone="sorry"), BODY, "Asha")[1])

    def test_user_text_is_never_filled_again(self):
        values = {"name": "{points}", "points": "secret"}
        self.assertEqual(fill("Hi {name} {other} {0.x}", values), "Hi {points} {other} {0.x}")


@override_settings(GEMINI_API_KEY="test-key")
class AiTests(SimpleTestCase):
    @override_settings(GEMINI_API_KEY="")
    def test_demo_mode_without_key(self):
        self.assertEqual(ai.write_with_ai(new_email(), "Asha", "Demo text"), ("Demo text", "demo"))

    @patch("mailhelper.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Dear Ms. Joshi"}]}
        ]}
        self.assertEqual(ai.write_with_ai(new_email(), "Asha", "Demo"), ("Dear Ms. Joshi", "gemini"))

    @patch("mailhelper.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("mailhelper.services.ai", "WARNING"):
            self.assertEqual(ai.write_with_ai(new_email(), "Asha", "Demo text")[1], "demo")


class DemoData:
    """Two users, one sample template and one email for each user."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        EmailTemplate.objects.create(name="Sample reply", intent="meeting", body=BODY)
        self.private = EmailTemplate.objects.create(
            name="Ravi's text", intent="meeting", body="{points}", owner=self.ravi)
        self.email, self.other = new_email(owner=self.asha), new_email(owner=self.ravi)
        self.email.save()
        self.other.save()
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "email_template_list", "email_template_create", "inbox",
                     "received_email_create", "write_reply", "reply_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["email_template_create", "inbox", "write_reply", "reply_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_private_rows_are_hidden(self):
        self.assertNotContains(self.client.get(reverse("email_template_list")), "Ravi")
        pages = [("email_template_detail", self.private),
                 ("email_template_update", self.private),
                 ("received_email_detail", self.other),
                 ("received_email_delete", self.other)]
        for name, row in pages:
            response = self.client.get(reverse(name, args=[row.pk]))
            self.assertEqual(response.status_code, 404)

    def test_reply_is_saved_private_and_never_sent(self):
        response = self.client.post(reverse("write_reply"), {"email": self.email.pk}, follow=True)
        self.assertContains(response, "Dear Ms. Joshi,")
        self.assertContains(response, "Demo mode")
        self.assertEqual(Reply.objects.get().template_name, "Sample reply")
        self.assertEqual(mail.outbox, [])
        self.client.force_login(self.ravi)
        for name in ["reply_detail", "reply_update", "reply_delete"]:
            page = reverse(name, args=[Reply.objects.get().pk])
            self.assertEqual(self.client.get(page).status_code, 404)

    def test_own_template_is_used_first(self):
        EmailTemplate.objects.create(name="My text", intent="meeting", body="{points}", owner=self.asha)
        self.client.post(reverse("write_reply"), {"email": self.email.pk})
        self.assertEqual(Reply.objects.get().template_name, "My text")

    def test_wrong_input_is_refused(self):
        data = {"name": "Bad", "intent": "other", "body": "Hello"}
        self.assertContains(self.client.post(reverse("email_template_create"), data), "Write {points}")
        data["body"] = "{points} {password}"
        self.assertContains(self.client.post(reverse("email_template_create"), data), "Use only")
        data = {"sender_name": "A", "subject": "B", "tone": "formal", "length": "short",
                "body": "x" * 5001, "key_points": "a\\nb\\nc\\nd\\ne\\nf"}
        response = self.client.post(reverse("received_email_create"), data)
        self.assertContains(response, "under 5000 characters")
        self.assertContains(response, "1 to 5 points")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_reply(self):
        response = self.client.post("/api/replies/", {"email": self.email.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["intent"], "meeting")

    def test_api_rules(self):
        """Another user's email cannot be used, and guests see nothing."""
        response = self.client.post("/api/replies/", {"email": self.other.pk})
        self.assertEqual(response.status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/templates/").status_code, 403)
''')
    error_pages(o)


LESSON = lesson19("intent check",
    code=[("mailhelper/tests.py", "def test_kinds_of_email", 10, "Test the logic", ["One small email for each kind.", "The question also says thank you, but it must still be a question."]),
          ("mailhelper/tests.py", "def test_user_text_is_never_filled_again", 3, "Test safe filling", ["A user can write `{points}` as a name.", "Our code must not fill it a second time."]),
          ("mailhelper/tests.py", "def test_private_rows_are_hidden", 9, "Test the security", ["Asha must not see Ravi's template or Ravi's email.", "Detail, edit and delete pages are checked."])],
    extra="Add a test for one keyword that you added to the list.")
code, LESSON = part(code, LESSON)
