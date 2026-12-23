from text import K

def code(o):
    o.write("fitness/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Exercise, Plan, Profile
from .services import ai
from .services.planner import WORKOUT_DAYS, build_week, fits


def gemini(text):
    return {"steps": [{"type": "model_output", "content": [{"type": "text", "text": text}]}]}


class RuleTests(SimpleTestCase):
    def test_every_plan_has_a_rest_day(self):
        for days, numbers in WORKOUT_DAYS.items():
            with self.subTest(days=days):
                self.assertEqual(len(numbers), days)
                self.assertLess(len(set(numbers)), 7)

    def test_exercise_must_fit_all_rules(self):
        me = Profile(level=1, equipment=["mat"], limits=["knee"], low_impact=True)
        good = Exercise(level=1, equipment="mat", avoid_for=["back"], low_impact=True)
        self.assertTrue(fits(good, me))
        wrong = [{"level": 2}, {"equipment": "band"}, {"avoid_for": ["knee"]}, {"low_impact": False}]
        for change in wrong:
            with self.subTest(change=change):
                values = {"level": 1, "equipment": "mat", "low_impact": True, **change}
                self.assertFalse(fits(Exercise(**values), me))


class AiTests(SimpleTestCase):
    profile = Profile(goal="stamina", level=1, days=3, minutes=20, limits=["knee"])

    @override_settings(GEMINI_API_KEY="")
    def test_no_key_uses_demo(self):
        text, source = ai.get_tips(self.profile)
        self.assertEqual(source, "demo")
        self.assertIn("full sentences", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("fitness.services.ai.requests.post")
    def test_gemini_answer_and_private_limits(self, post):
        post.return_value.json.return_value = gemini("Well done for starting.")
        self.assertEqual(ai.get_tips(self.profile), ("Well done for starting.", "gemini"))
        self.assertNotIn("knee", post.call_args.kwargs["json"]["input"].lower())

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("fitness.services.ai.requests.post")
    def test_problems_use_demo(self, post):
        post.return_value.json.return_value = gemini("Lose weight fast!")
        with self.assertLogs("fitness.services.ai", "WARNING"):
            self.assertEqual(ai.get_tips(self.profile)[1], "demo")
            post.side_effect = requests.ConnectionError
            self.assertEqual(ai.get_tips(self.profile)[1], "demo")


@override_settings(GEMINI_API_KEY="")
class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0, stdout=open("/dev/null", "w"))

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.profile = Profile.objects.create(user=self.asha, days=3, minutes=20, limits=["knee"])
        self.client.force_login(self.asha)

    def make_plan(self):
        self.client.post(reverse("planner"))
        return self.asha.plans.first()

    def test_week_respects_time_and_limits(self):
        exercises = list(Exercise.objects.all())
        for days in range(2, 7):
            for minutes in [10, 20, 45]:
                self.profile.days, self.profile.minutes = days, minutes
                week = build_week(self.profile, exercises)
                workouts = [day for day in week if day["steps"]]
                self.assertEqual((len(week), len(workouts)), (7, days))
                for day in workouts:
                    names = [step["name"] for step in day["steps"]]
                    self.assertLessEqual(day["minutes"], minutes)
                    self.assertGreater(len(names), 2)
                    self.assertEqual(len(names), len(set(names)))
                    self.assertNotIn("Chair Sit to Stand", names)  # not for a sore knee

    def test_every_limit_still_gives_a_plan(self):
        self.profile.limits = [key for key, label in Exercise.LIMITS]
        week = build_week(self.profile, list(Exercise.objects.all()))
        self.assertEqual(sum(bool(day["steps"]) for day in week), 3)

    def test_every_page_has_the_safety_note(self):
        plan = self.make_plan()
        names = ["home", "about", "exercise_list", "exercise_create", "profile", "profile_edit",
                 "planner", "plan_list", "dashboard"]
        for url in [reverse(name) for name in names] + [reverse("plan_detail", args=[plan.pk])]:
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), "Stop if you feel pain")

    def test_guest_must_log_in(self):
        self.client.logout()
        for name in ["exercise_create", "profile", "planner", "plan_list", "dashboard"]:
            self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_profile_refuses_unsafe_answers(self):
        good = {"goal": "general", "level": 1, "days": 3, "minutes": 20, "is_ready": "on"}
        for change in [{"days": 7}, {"minutes": 90}, {"is_ready": ""}, {"limits": ["hair"]}]:
            with self.subTest(change=change):
                response = self.client.post(reverse("profile_edit"), {**good, **change})
                self.assertTrue(response.context["form"].errors)
        self.assertRedirects(self.client.post(reverse("profile_edit"), good), reverse("profile"))

    def test_mark_a_workout_once(self):
        plan = self.make_plan()
        for effort in [2, 3]:
            self.client.post(reverse("log_save", args=[plan.pk]), {"day": 0, "effort": effort})
        self.assertEqual(plan.logs.get().effort, 3)
        response = self.client.post(
            reverse("log_save", args=[plan.pk]), {"day": 1, "effort": 2}, follow=True)
        self.assertContains(response, "This is a rest day")
        self.assertEqual(plan.logs.count(), 1)

    def test_other_users_get_404(self):
        plan = self.make_plan()
        mine = Exercise.objects.create(owner=self.asha, name="My move", muscle="core", how_to="Move")
        self.client.force_login(self.ravi)
        for name, pk in [("plan_detail", plan.pk), ("plan_delete", plan.pk),
                         ("exercise_detail", mine.pk), ("exercise_update", mine.pk)]:
            self.assertEqual(self.client.get(reverse(name, args=[pk])).status_code, 404)

    def test_search_leaves_out_sore_area(self):
        response = self.client.get(reverse("exercise_list"), {"q": "wall", "sore": "knee"})
        names = [exercise.name for exercise in response.context["page"]]
        self.assertIn("Wall Push-up", names)
        self.assertNotIn("Wall Sit", names)

    def test_dashboard_adds_minutes(self):
        plan = self.make_plan()
        for day in [0, 2]:
            self.client.post(reverse("log_save", args=[plan.pk]), {"day": day, "effort": 2})
        stats = self.client.get(reverse("dashboard")).context["stats"]
        total = plan.week[0]["minutes"] + plan.week[2]["minutes"]
        self.assertEqual((stats["count"], stats["minutes"]), (2, total))
        self.assertEqual(sum(stats["area_chart"]["values"]), total - 10)  # without warm-up

    def test_api_builds_a_plan(self):
        response = self.client.post("/api/plans/")
        self.assertEqual((response.status_code, len(response.json()["week"])), (201, 7))
        url = f"/api/plans/{response.json()['id']}/done/"
        self.assertEqual(self.client.post(url, {"day": 0, "effort": 1}).status_code, 200)
        self.assertEqual(self.client.post(url, {"day": 1}).status_code, 400)

    def test_api_permissions(self):
        plan, sample = self.make_plan(), Exercise.objects.first()
        self.assertEqual(self.client.delete(f"/api/exercises/{sample.pk}/").status_code, 404)
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(f"/api/plans/{plan.pk}/").status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get("/api/exercises/").status_code, 403)
''')
    t = "fitness/tests.py"
    o.replace(t, 'call_command("seed_demo", verbosity=0, stdout=open("/dev/null", "w"))', 'call_command("seed_demo", stdout=StringIO())')
    o.replace(t, "from unittest.mock", "from io import StringIO\nfrom unittest.mock")
    o.replace(t, "import Exercise, Plan, Profile", "import Exercise, Profile")
    K.error_pages(o)

LESSON = K.L19(16,
    goal="Write automatic tests for safety, plans and privacy, and add friendly error pages.",
    concepts=[("Unit test", "Checks one small function, such as `fits`."),
              ("subTest", "Runs the same check with many values and names the one that fails."),
              ("Mock", "A fake replacement, so tests do not call the real AI.")],
    code=[("fitness/tests.py", "def test_every_limit", 4, "Test the hardest case", ["All four sore areas are ticked.", "The user must still get three gentle workouts."]),
          ("fitness/tests.py", "def test_gemini_answer_and_private", 4, "Test privacy", ["`patch` replaces the real network call.", "The sore knee must not be in the text for the AI."]),
          ("fitness/tests.py", "def test_guest_must", 4, "Test the login rule", ["The test opens pages as a guest.", "Each page must lead to the login page."])],
    build=["Write tests for `fits` and the rest days.", "Test 15 mixes of days and minutes in one test.", "Test AI success, failure and private data.", "Test pages, login rules and other users.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    task=["Test that no workout is longer than the chosen minutes.", "Test that exercises for a sore area never appear.", "Test that users cannot open each other's plans.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you remove a rule from fits, a test fails"],
    extra="Add a test that checks the search for low-impact exercises.")
