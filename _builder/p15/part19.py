from text import K

def code(o):
    o.write("journal/tests.py", '''
from datetime import timedelta
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Entry, JournalLock, Reflection
from .services import ai
from .services.patterns import find_words
from .services.safety import needs_help

GEMINI = {"steps": [{"type": "model_output", "content": [{"type": "text", "text": "I hear you."}]}]}
HEAVY = "I don\\u2019t want to live like this."


class LogicTests(SimpleTestCase):
    def test_crisis_words_are_found(self):
        for text in ["I want to die", "I DON'T want to live", HEAVY, "thinking about self-harm"]:
            with self.subTest(text=text):
                self.assertTrue(needs_help(text))

    def test_normal_text_is_not_flagged(self):
        for text in ["My phone died today", "The exam was hard", "I want to diet", ""]:
            with self.subTest(text=text):
                self.assertFalse(needs_help(text))

    def test_words_on_better_and_harder_days(self):
        entries = [Entry(mood=m, text=t) for m, t in [
            (5, "Cricket with friends"), (5, "Friends came home"), (1, "Exam notes"), (1, "Exam again")]]
        better, harder = find_words(entries)
        self.assertEqual((better[0]["word"], better[0]["average"]), ("friends", 5))
        self.assertEqual((harder[0]["word"], harder[0]["average"]), ("exam", 1))


@override_settings(GEMINI_API_KEY="test-key")
@patch("journal.services.ai.requests.post")
class ConsentTests(SimpleTestCase):
    """These tests have a key, so a mistake would really call the AI."""
    entry = Entry(mood=2, text="Long day with exam notes.")

    def test_nothing_is_sent_without_consent(self, post):
        self.assertEqual(ai.get_reflection(self.entry, allow_ai=False)[1], "demo")
        post.assert_not_called()

    def test_crisis_text_never_reaches_the_ai(self, post):
        with self.assertRaises(ai.HelpFirst):
            ai.get_reflection(Entry(mood=1, text=HEAVY), allow_ai=True)
        post.assert_not_called()

    def test_gemini_answer_with_consent(self, post):
        post.return_value.json.return_value = GEMINI
        result = ai.get_reflection(self.entry, allow_ai=True)
        self.assertEqual(result, ("I hear you.", "gemini"))

    def test_no_internet_uses_demo(self, post):
        post.side_effect = requests.ConnectionError
        with self.assertLogs("journal.services.ai", "WARNING") as logs:
            self.assertEqual(ai.get_reflection(self.entry, allow_ai=True)[1], "demo")
        self.assertNotIn("exam", str(logs.output))


class DemoData:
    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.entry = Entry.objects.create(owner=self.asha, mood=4, text="Tea with friends.")
        self.client.force_login(self.asha)

    def add_pin(self):
        lock = JournalLock(user=self.asha)
        lock.set_pin("2580")
        lock.save()


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens_with_help_numbers(self):
        names = ["home", "about", "help", "entry_list", "entry_create", "patterns", "dashboard",
                 "privacy", "delete_all"]
        for name in names:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, "14416")
                self.assertContains(response, "112")

    def test_guest_sees_only_samples(self):
        self.client.logout()
        Entry.objects.create(mood=3, text="Invented sample")
        response = self.client.get(reverse("entry_list"))
        self.assertContains(response, "Invented sample")
        self.assertNotContains(response, "Tea with friends")
        for name in ["entry_create", "patterns", "dashboard", "privacy", "export"]:
            self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_user_gets_404(self):
        self.client.force_login(self.ravi)
        for name in ["entry_detail", "entry_update", "entry_delete", "reflect"]:
            response = self.client.get(reverse(name, args=[self.entry.pk]))
            self.assertEqual(response.status_code, 404)

    def test_heavy_entry_shows_help_and_no_ai(self):
        with override_settings(GEMINI_API_KEY="test-key"), patch("journal.services.ai.requests.post") as post:
            data = {"date": timezone.localdate(), "mood": 1, "text": HEAVY}
            response = self.client.post(reverse("entry_create"), data, follow=True)
            self.assertContains(response, "You do not have to carry this alone")
            self.assertNotContains(response, "Kind reflection")
            pk = response.context["entry"].pk
            self.client.post(reverse("reflect", args=[pk]), {"allow_ai": "on"})
            post.assert_not_called()
        self.assertEqual(Reflection.objects.count(), 0)

    def test_future_date_is_refused(self):
        data = {"date": timezone.localdate() + timedelta(days=1), "mood": 3, "text": "Hello"}
        self.assertContains(self.client.post(reverse("entry_create"), data), "in the future")

    def test_pin_locks_pages_and_api(self):
        self.add_pin()
        for name in ["entry_list", "entry_create", "patterns", "dashboard", "export", "privacy"]:
            self.assertRedirects(self.client.get(reverse(name)), reverse("unlock"))
        self.assertEqual(self.client.get("/api/entries/").status_code, 403)
        self.client.post(reverse("unlock"), {"pin": "2580"})
        self.assertContains(self.client.get(reverse("entry_list")), "Tea with friends")

    def test_five_wrong_pins_log_out(self):
        self.add_pin()
        for _ in range(5):
            self.client.post(reverse("unlock"), {"pin": "0000"})
        self.assertIn("/accounts/login/", self.client.get(reverse("unlock")).url)

    def test_export_and_delete(self):
        Entry.objects.create(owner=self.ravi, mood=2, text="Private words of Ravi")
        response = self.client.get(reverse("export"))
        self.assertEqual([e["text"] for e in response.json()["entries"]], ["Tea with friends."])
        self.client.post(reverse("delete_all"), {"password": "wrong"})
        self.assertEqual(self.asha.entries.count(), 1)
        self.client.post(reverse("delete_all"), {"password": "demo-pass-123"})
        self.assertEqual((self.asha.entries.count(), self.ravi.entries.count()), (0, 1))


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_entry_and_flags_heavy_text(self):
        data = {"mood": 1, "text": HEAVY, "feelings": ["sad"]}
        response = self.client.post("/api/entries/", data, content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["needs_help"])
        answer = self.client.post(f"/api/entries/{response.json()['id']}/reflect/", {"allow_ai": True})
        self.assertEqual(answer.json()["tele_manas"], "14416")

    def test_api_is_private(self):
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get("/api/entries/").json()["count"], 0)
        self.assertEqual(self.client.get(f"/api/entries/{self.entry.pk}/").status_code, 404)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/entries/").status_code, 403)
''')
    K.error_pages(o)

LESSON = K.L19(18,
    goal="Write automatic tests for safety, privacy and the main features, and add friendly error pages.",
    concepts=[("Unit test", "Checks one small function, such as the safety check."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement. Here it proves that the AI was not called.")],
    code=[("journal/tests.py", "def test_nothing_is_sent_without_consent", 3, "Prove that nothing is sent", ["A test key is set, so the app could call the AI.", "`assert_not_called` proves that it did not."]),
          ("journal/tests.py", "def test_crisis_text_never_reaches", 4, "Help comes before AI", ["Consent is given, but the text has crisis words.", "The AI must still not be called."]),
          ("journal/tests.py", "def test_five_wrong_pins", 5, "Test the PIN", ["The test types a wrong PIN five times.", "Then the user must log in again."])],
    build=["Write tests for the safety check first. They are the most important.", "Test that nothing is sent without permission.", "Test pages, login rules, the PIN and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    task=["Test 4 heavy sentences and 4 normal sentences.", "Test that the AI is never called without permission.", "Test that users cannot open each other's entries.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you remove the safety check, a test fails"],
    extra="Add a test for the automatic lock after 10 minutes. Use patch to change the time.")
