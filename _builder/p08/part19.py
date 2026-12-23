import kit
from text import k

def code(o):
    o = k.ops(o)
    o.write("travel/tests.py", '''
import json
from datetime import time, timedelta
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Place, Plan, Trip
from .services import ai
from .services.distance import distance_km
from .services.planner import plan_day

START = (23.00, 72.50)


def make_place(name, lat=23.01, **details):
    return Place(name=name, city="Testpur", lat=lat, lng=72.50, **details)


class PlannerTests(SimpleTestCase):
    def plan(self, places, budget=1000, end=18):
        return plan_day(places, START, budget, time(9), time(end))

    def test_distance(self):
        # One degree of latitude is about 111 km.
        self.assertAlmostEqual(distance_km(22, 72, 23, 72), 111.2, places=1)

    def test_nearest_place_is_first(self):
        plan = self.plan([make_place("Far", lat=23.10), make_place("Near")])
        self.assertEqual([stop["name"] for stop in plan["stops"]], ["Near", "Far"])

    def test_budget_is_respected(self):
        plan = self.plan([make_place("Free"), make_place("Costly", ticket=900)], budget=500)
        self.assertEqual([stop["name"] for stop in plan["stops"]], ["Free"])
        self.assertEqual(plan["skipped"][0]["reason"], "Not enough money left")
        self.assertLessEqual(plan["total_cost"], 500)

    def test_end_time_is_respected(self):
        places = [make_place("A"), make_place("B"), make_place("C")]
        plan = self.plan(places, end=11)
        self.assertEqual(len(plan["stops"]), 1)
        self.assertEqual(plan["skipped"][0]["reason"], "Not enough time left")

    def test_waits_until_the_place_opens(self):
        stop = self.plan([make_place("Late", opens=time(11), closes=time(18))])["stops"][0]
        self.assertEqual(stop["enter"], "11:00")
        self.assertGreater(stop["wait"], 0)



class DemoData:
    """Two users, two places and one trip for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.fort = make_place("Old Fort")
        self.fort.save()
        self.private = make_place("Secret Garden", owner=self.ravi)
        self.private.save()
        self.trip = Trip.objects.create(
            owner=self.asha, city="Testpur", date=timezone.localdate(),
            interests=["history"], start_lat=START[0], start_lng=START[1])
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "place_list", "place_create", "trip_create", "plan_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["place_create", "trip_create", "plan_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_data_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("place_list")), "Secret Garden")
        address = reverse("place_detail", args=[self.private.pk])
        self.assertEqual(self.client.get(address).status_code, 404)
        self.client.force_login(self.ravi)
        address = reverse("trip_detail", args=[self.trip.pk])
        self.assertEqual(self.client.get(address).status_code, 404)

    def test_plan_is_saved(self):
        response = self.client.post(reverse("trip_detail", args=[self.trip.pk]), follow=True)
        self.assertContains(response, "Old Fort")
        self.assertContains(response, "Demo answer")
        self.assertEqual(len(Plan.objects.get().stops), 1)

    def test_past_date_is_refused(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        response = self.client.post(reverse("trip_create"), {
            "date": yesterday, "start_time": "09:00", "end_time": "10:00", "budget": 500,
            "interests": ["history"], "start_lat": 23, "start_lng": 72.5})
        self.assertContains(response, "today or a later date")
        self.assertContains(response, "at least 2 hours")

    def test_search(self):
        self.assertContains(self.client.get(reverse("place_list"), {"q": "fort"}), "Old Fort")
        self.assertContains(self.client.get(reverse("place_list"), {"q": "beach"}), "No places found.")


@override_settings(GEMINI_API_KEY="test-key")
class AiTests(DemoData, TestCase):
    def fake(self, post, stops):
        text = json.dumps({"stops": stops, "tips": ["Carry water"]})
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": text}]}]}

    @patch("travel.services.ai.requests.post")
    def test_gemini_plan_is_checked(self, post):
        costly = make_place("Costly Museum", ticket=5000)
        costly.save()
        # The answer has a place that is too costly, an unknown place and a repeated place.
        self.fake(post, [{"place": n, "why": "Nice"} for n in [costly.pk, self.fort.pk, 999, self.fort.pk]])
        plan, source = ai.make_plan(self.trip)
        self.assertEqual(source, "gemini")
        self.assertEqual([stop["name"] for stop in plan["stops"]], ["Old Fort"])
        self.assertEqual(plan["skipped"], [
            {"name": "Costly Museum", "reason": "Not enough money left"}])
        self.assertLessEqual(plan["total_cost"], self.trip.budget)

    @patch("travel.services.ai.requests.post")
    def test_wrong_answer_uses_demo(self, post):
        self.fake(post, "no list here")
        with self.assertLogs("travel.services.ai", "WARNING"):
            self.assertEqual(ai.make_plan(self.trip)[1], "demo")

    @patch("travel.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("travel.services.ai", "WARNING"):
            plan, source = ai.make_plan(self.trip)
        self.assertEqual((plan["stops"][0]["name"], source), ("Old Fort", "demo"))


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_plan(self):
        response = self.client.post("/api/plans/", {"trip": self.trip.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["stops"][0]["name"], "Old Fort")

    def test_api_refuses_other_users_trip(self):
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.post("/api/plans/", {"trip": self.trip.pk}).status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/places/").status_code, 403)
''')
    kit.error_pages(o)

LESSON = k.t(kit.lesson19(17,
    analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
    code=[("travel/tests.py", "def test_nearest_place_is_first", 3, "Test the logic", ["The far place is written first on purpose.", "The planner must still choose the near one."]),
          ("travel/tests.py", "def test_other_users_data_is_hidden", 7, "Test the security", ["Asha must not see Ravi's private place.", "Ravi must not open Asha's trip."]),
          ("travel/tests.py", "def test_plan_is_saved", 5, "Test the full flow", ["The test presses the button like a browser.", "Then it checks the page and the database."])],
    build=["Write planner tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    task=["Write 3 tests for the planner.", "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the planner, a test fails"],
    extra="Add a test for deleting a plan."))
