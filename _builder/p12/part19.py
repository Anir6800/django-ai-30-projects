from text import K

def code(o):
    o.write("teams/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Invite, Profile, ProjectIdea, Skill
from .services import ai
from .services.matcher import jaccard, suggest_team

SUMMARY = "A website that shows free library seats to every student in the college."
MATCH = {"covers": ["Django"], "shared_interests": ["Web"], "shared_days": []}


class MatcherTests(SimpleTestCase):
    def test_jaccard(self):
        self.assertEqual(jaccard(["web", "ai"], ["web", "games"]), 1 / 3)
        self.assertEqual(jaccard([], []), 0)

    def test_team_covers_missing_skills(self):
        matches = [
            {"covers": ["Django"], "score": 90},
            {"covers": ["SQL", "Testing"], "score": 50},
        ]
        team, left = suggest_team(matches, {"Django", "SQL", "Testing", "Android"})
        self.assertEqual([m["score"] for m in team], [50, 90])
        self.assertEqual(left, ["Android"])


@override_settings(GEMINI_API_KEY="")
class MessageTests(SimpleTestCase):
    idea = ProjectIdea(title="Seat Tracker", summary=SUMMARY)

    def test_demo_mode_without_key(self):
        text, source = ai.get_message(self.idea, MATCH)
        self.assertEqual(source, "demo")
        self.assertIn("Django", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("teams.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Join us!"}]}
        ]}
        self.assertEqual(ai.get_message(self.idea, MATCH), ("Join us!", "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("teams.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("teams.services.ai", "WARNING"):
            self.assertEqual(ai.get_message(self.idea, MATCH)[1], "demo")


class DemoData:
    """Asha owns an idea, Ravi can help, and Zoya is a stranger."""

    def setUp(self):
        skills = {name: Skill.objects.create(name=name) for name in ["Django", "SQL", "Writing"]}
        self.asha = self.add_user("asha", [skills["Writing"]], "asha@example.com")
        self.ravi = self.add_user("ravi", [skills["Django"]], "90000 00002")
        self.zoya = self.add_user("zoya", [skills["SQL"]], "90000 00003")
        self.idea = ProjectIdea.objects.create(
            title="Seat Tracker", topic="web", summary=SUMMARY, owner=self.asha)
        self.idea.skills.set(skills.values())
        self.sample = ProjectIdea.objects.create(title="Bus App", topic="mobile", summary=SUMMARY)
        self.client.force_login(self.asha)

    def add_user(self, name, skills, contact):
        user = User.objects.create_user(name, password="demo-pass-123")
        profile = Profile.objects.create(
            user=user, name=name.title(), course="IT", contact=contact,
            interests=["web"], free_days=["sat"], is_open=True)
        profile.skills.set(skills)
        return user

    def invite_url(self):
        return reverse("invite", args=[self.idea.pk, self.ravi.profile.pk])

    def send(self):
        self.client.post(self.invite_url(), {"action": "send", "message": "Please join"})
        return Invite.objects.get()


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "idea_list", "idea_create", "profile", "profile_edit",
                 "invite_list", "dashboard"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["idea_create", "profile", "invite_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_idea_is_hidden(self):
        self.client.force_login(self.zoya)
        self.assertNotContains(self.client.get(reverse("idea_list")), "Seat Tracker")
        for name in ["idea_detail", "idea_update", "idea_delete", "matches"]:
            response = self.client.get(reverse(name, args=[self.idea.pk]))
            self.assertEqual(response.status_code, 404)

    def test_matches_show_score_but_not_contact(self):
        response = self.client.get(reverse("matches", args=[self.idea.pk]))
        # Ravi covers 1 of 2 missing skills (30) and shares interests (20) and days (20).
        self.assertContains(response, "70% match")
        self.assertNotContains(response, "90000")

    def test_hidden_profile_is_not_matched(self):
        Profile.objects.filter(user=self.ravi).update(is_open=False)
        response = self.client.get(reverse("matches", args=[self.idea.pk]))
        self.assertNotContains(response, "Ravi")
        self.assertEqual(self.client.get(self.invite_url()).status_code, 404)

    def test_accept_shares_contact_and_skills(self):
        invite = self.send()
        self.assertNotContains(self.client.get(reverse("invite_list")), "90000 00002")
        self.client.force_login(self.ravi)
        self.client.post(reverse("invite_answer", args=[invite.pk]), {"answer": "accept"})
        self.assertContains(self.client.get(reverse("invite_list")), "asha@example.com")
        self.client.force_login(self.asha)
        self.assertContains(self.client.get(reverse("invite_list")), "90000 00002")
        self.assertEqual(self.idea.missing_skills(), {"SQL"})

    def test_stranger_cannot_answer(self):
        invite = self.send()
        self.client.force_login(self.zoya)
        url = reverse("invite_answer", args=[invite.pk])
        response = self.client.post(url, {"answer": "accept"})
        self.assertEqual(response.status_code, 404)

    def test_second_invite_is_refused(self):
        self.send()
        response = self.client.post(
            self.invite_url(), {"action": "send", "message": "Again"}, follow=True)
        self.assertContains(response, "already invited")
        self.assertEqual(Invite.objects.count(), 1)

    def test_search_and_topic(self):
        self.assertContains(self.client.get(reverse("idea_list"), {"q": "django"}), "Seat Tracker")
        response = self.client.get(reverse("idea_list"), {"topic": "mobile"})
        self.assertNotContains(response, "Seat Tracker")
        self.assertContains(response, "Bus App")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_sends_invite(self):
        data = {"idea": self.idea.pk, "person": self.ravi.profile.pk, "message": "Join"}
        response = self.client.post("/api/invites/", data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["score"], 70)
        self.assertEqual(self.client.post("/api/invites/", data).status_code, 400)

    def test_api_refuses_other_users_idea(self):
        self.client.force_login(self.zoya)
        data = {"idea": self.idea.pk, "person": self.ravi.profile.pk, "message": "Join"}
        self.assertEqual(self.client.post("/api/invites/", data).status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/ideas/").status_code, 403)
''')
    K.error_pages(o)

LESSON = K.L19(17,
    concepts=[("Unit test", "Checks one small function, such as the matcher."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
    code=[("teams/tests.py", "def test_jaccard", 3, "Test the logic", ["The name says what is tested.", "`assertEqual` compares the real and expected answers."]),
          ("teams/tests.py", "def test_stranger_cannot_answer", 6, "Test the security", ["Zoya tries to answer Ravi's invite.", "The app must reply with 404."]),
          ("teams/tests.py", "def test_accept_shares_contact", 10, "Test the full flow", ["The contact is hidden before Ravi accepts.", "After that, both see the contact and Django is no longer missing."])],
    build=["Write matcher tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private contact details.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    task=["Write 2 tests for the matcher.", "Test that guests are sent to the login page.", "Test that contact details stay hidden until the invite is accepted.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the matcher, a test fails"],
    extra="Add a test for removing an invite.")
