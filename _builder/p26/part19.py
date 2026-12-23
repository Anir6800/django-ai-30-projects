from text import K

def code(o):
    o.write("exchange/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import ExchangeRequest, Message, Profile, Skill
from .services import ai
from .services.matcher import two_way

MATCH = {"they_teach": ["Guitar"], "i_teach": ["Python"], "times": ["Weekend mornings"]}


class MatcherTests(SimpleTestCase):
    def test_one_side_empty_gives_zero(self):
        self.assertEqual(two_way(1, 0), 0)
        self.assertEqual(two_way(0, 0), 0)

    def test_harmonic_mean(self):
        self.assertEqual(two_way(1, 1), 1)
        self.assertAlmostEqual(two_way(0.5, 1), 0.67, places=2)


@override_settings(GEMINI_API_KEY="")
class FirstMessageTests(SimpleTestCase):
    def test_demo_mode_without_key(self):
        text, source = ai.get_message(MATCH)
        self.assertEqual(source, "demo")
        self.assertIn("Guitar", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("exchange.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Hi there!"}]}
        ]}
        self.assertEqual(ai.get_message(MATCH), ("Hi there!", "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("exchange.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("exchange.services.ai", "WARNING"):
            self.assertEqual(ai.get_message(MATCH)[1], "demo")


class DemoData:
    """Asha and Ravi can swap Python and Guitar. Zoya is a stranger."""

    def setUp(self):
        for name in ["Python", "Guitar", "Chess"]:
            Skill.objects.create(name=name, category="tech", description="Test", is_approved=True)
        self.asha = self.add_user("asha", "Python", "Guitar")
        self.ravi = self.add_user("ravi", "Guitar", "Python")
        self.zoya = self.add_user("zoya", "Chess", "Guitar")
        self.client.force_login(self.asha)

    def add_user(self, name, teaches, learns):
        user = User.objects.create_user(name, password="demo-pass-123")
        profile = Profile.objects.create(
            user=user, name=name.title(), free_times=["we_morning"], is_open=True)
        profile.teaches.set(Skill.objects.filter(name=teaches))
        profile.learns.set(Skill.objects.filter(name=learns))
        return user

    def send(self):
        url = reverse("request_create", args=[self.ravi.profile.pk])
        self.client.post(url, {"action": "send", "text": "Shall we swap?"})
        return ExchangeRequest.objects.get()

    def answer(self, exchange, user, action):
        self.client.force_login(user)
        url = reverse("request_status", args=[exchange.pk])
        response = self.client.post(url, {"action": action})
        exchange.refresh_from_db()
        return response


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "skill_list", "skill_create", "profile", "profile_edit",
                 "match_list", "request_list", "dashboard"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["skill_create", "profile", "match_list", "request_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_new_skill_waits_for_approval(self):
        data = {"name": "Juggling", "category": "sport", "description": "Keep three balls in the air."}
        self.client.post(reverse("skill_create"), data)
        self.assertContains(self.client.get(reverse("skill_list")), "Waiting for approval")
        self.client.force_login(self.ravi)
        self.assertNotContains(self.client.get(reverse("skill_list")), "Juggling")

    def test_matches(self):
        response = self.client.get(reverse("match_list"))
        self.assertContains(response, "100% match")
        self.assertContains(response, "Ravi")
        self.assertNotContains(response, "Zoya")

    def test_hidden_profile_is_not_found(self):
        Profile.objects.filter(user=self.ravi).update(is_open=False)
        self.assertNotContains(self.client.get(reverse("match_list")), "Ravi")
        url = reverse("request_create", args=[self.ravi.profile.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_chat_opens_only_after_accept(self):
        exchange = self.send()
        chat = reverse("request_detail", args=[exchange.pk])
        self.client.post(chat, {"text": "Too early"})
        self.assertEqual(Message.objects.count(), 1)
        self.answer(exchange, self.asha, "accept")  # the sender cannot accept
        self.assertEqual(exchange.status, "pending")
        self.answer(exchange, self.ravi, "accept")
        self.client.post(chat, {"text": "Saturday is fine"})
        self.assertEqual(Message.objects.count(), 2)

    def test_closed_chat_takes_no_messages(self):
        exchange = self.send()
        self.answer(exchange, self.ravi, "accept")
        self.answer(exchange, self.ravi, "close")
        self.client.post(reverse("request_detail", args=[exchange.pk]), {"text": "Hello?"})
        self.assertEqual(Message.objects.count(), 1)

    def test_stranger_cannot_read_chat(self):
        exchange = self.send()
        self.client.force_login(self.zoya)
        for name in ["request_detail", "new_messages", "request_status"]:
            response = self.client.get(reverse(name, args=[exchange.pk]))
            self.assertEqual(response.status_code, 404)

    def test_polling_returns_only_new_messages(self):
        exchange = self.send()
        url = reverse("new_messages", args=[exchange.pk])
        self.assertEqual(len(self.client.get(url).json()["messages"]), 1)
        newest = Message.objects.get().pk
        self.assertEqual(self.client.get(url, {"after": newest}).json()["messages"], [])
        self.assertEqual(self.client.get(url, {"after": "abc"}).status_code, 200)

    def test_search(self):
        response = self.client.get(reverse("skill_list"), {"q": "guitar"})
        self.assertContains(response, "Guitar")
        self.assertNotContains(response, "Chess")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_sends_request_once(self):
        data = {"receiver": self.ravi.profile.pk, "text": "Shall we swap?"}
        response = self.client.post("/api/requests/", data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["score"], 100)
        self.assertEqual(self.client.post("/api/requests/", data).status_code, 400)

    def test_api_shows_only_my_requests(self):
        self.send()
        self.client.force_login(self.zoya)
        self.assertEqual(self.client.get("/api/requests/").json()["count"], 0)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/skills/").status_code, 403)
''')
    K.error_pages(o)

LESSON = K.L19(18,
    concepts=[("Unit test", "Checks one small function, such as the two-way score."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
    code=[("exchange/tests.py", "def test_harmonic_mean", 3, "Test the logic", ["Two full sides give 1.", "`assertAlmostEqual` is used for decimal numbers."]),
          ("exchange/tests.py", "def test_stranger_cannot_read_chat", 6, "Test the security", ["Zoya tries three addresses of a private chat.", "Each one must reply with 404."]),
          ("exchange/tests.py", "def test_chat_opens_only_after_accept", 11, "Test the full flow", ["A message before Accept is not saved.", "The sender cannot accept their own request."])],
    build=["Write matcher tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private chats.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    task=["Write 2 tests for the two-way score.", "Test that guests are sent to the login page.", "Test that a stranger cannot read a chat.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the matcher, a test fails"],
    extra="Add a test for ticking the same skill on both sides of the profile.")
