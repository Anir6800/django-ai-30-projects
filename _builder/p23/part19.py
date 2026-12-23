import kit
from text import k

def code(o):
    o = k.ops(o)
    o.write("services_app/tests.py", '''
from datetime import timedelta
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Area, Booking, Provider, Review
from .services import ai
from .services.distance import distance_km
from .services.nearby import find_nearby
from .services.ranking import fair_rating, score

TODAY = timezone.localdate()


class RankingTests(SimpleTestCase):
    def test_distance(self):
        # One degree of latitude is about 111 km.
        self.assertAlmostEqual(distance_km(22, 72, 23, 72), 111.2, places=1)

    def test_one_review_is_not_enough(self):
        self.assertEqual(fair_rating([5]), 3.5)
        self.assertGreater(fair_rating([5, 5, 5, 4]), fair_rating([5]))

    def test_score_limits(self):
        self.assertEqual(score(0, 10, [5] * 1000)["score"], 100)
        self.assertEqual(score(10, 10, [1] * 1000)["score"], 0)


''' + kit.ai_tests('ai.write_request("Plumber", "The tap is leaking")', "tap is leaking").lstrip() + '''

class DemoData:
    """Asha is a customer. Ravi is an electrician with an account. The other two are samples."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        near = Area.objects.create(name="Near", city="Testpur", lat=23.01, lng=72.50)
        far = Area.objects.create(name="Far", city="Testpur", lat=23.05, lng=72.50)

        def provider(name, area, phone, owner=None):
            return Provider.objects.create(name=name, area=area, phone=phone, owner=owner, rate=200,
                                           category="electrician", about="House wiring")

        self.ravis = provider("Ravi Electric", near, "0000000011", self.ravi)
        self.sample = provider("Sample Electric", near, "0000000012")
        self.far = provider("Far Electric", far, "0000000013")
        self.client.force_login(self.asha)

    def book(self, provider, date=TODAY, hour=10):
        data = {"date": date, "hour": hour, "message": "The fan is not working."}
        address = reverse("booking_create", args=[provider.pk])
        return self.client.post(address, data, follow=True)

    def set_status(self, booking, status):
        address = reverse("booking_status", args=[booking.pk])
        return self.client.post(address, {"status": status}, follow=True)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_nearby_uses_distance_and_reviews(self):
        self.assertEqual(find_nearby(23.0, 72.5, 10)[-1]["provider"], self.far)
        for _ in range(4):
            Review.objects.create(provider=self.sample, stars=5)
        self.assertEqual(find_nearby(23.0, 72.5, 10)[0]["provider"], self.sample)
        self.assertEqual(len(find_nearby(23.0, 72.5, 2)), 2)

    def test_every_page_opens(self):
        names = ["home", "about", "provider_list", "provider_create", "nearby",
                 "booking_list", "dashboard"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["provider_create", "booking_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_phone_is_hidden_until_accepted(self):
        self.assertNotContains(self.book(self.ravis), "0000000011")
        booking = Booking.objects.get()
        self.set_status(booking, "accepted")  # the customer cannot accept
        booking.refresh_from_db()
        self.assertEqual(booking.status, "requested")
        self.client.force_login(self.ravi)
        self.set_status(booking, "accepted")
        self.client.force_login(self.asha)
        page = self.client.get(reverse("booking_detail", args=[booking.pk]))
        self.assertContains(page, "0000000011")

    def test_same_time_cannot_be_booked_twice(self):
        self.book(self.sample)
        self.assertContains(self.book(self.sample), "already taken")
        self.assertEqual(Booking.objects.count(), 1)

    def test_past_date_is_refused(self):
        page = self.book(self.sample, date=TODAY - timedelta(days=1))
        self.assertContains(page, "today or a later date")

    def test_review_only_after_completed_booking(self):
        self.book(self.sample)
        booking = Booking.objects.get()
        address = reverse("review_create", args=[booking.pk])
        self.client.post(address, {"stars": 5})
        self.assertEqual(Review.objects.count(), 0)
        self.set_status(booking, "completed")
        self.client.post(address, {"stars": 5})
        self.client.post(address, {"stars": 1})  # a second review is refused
        self.assertEqual(Review.objects.get().stars, 5)

    def test_other_people_cannot_open_or_edit(self):
        self.book(self.sample)
        self.client.force_login(self.ravi)
        address = reverse("booking_detail", args=[Booking.objects.get().pk])
        self.assertEqual(self.client.get(address).status_code, 404)
        address = reverse("provider_update", args=[self.sample.pk])
        self.assertEqual(self.client.get(address).status_code, 404)

    def test_search(self):
        page = self.client.get(reverse("provider_list"), {"q": "ravi"})
        self.assertContains(page, "Ravi Electric")
        self.assertNotContains(page, "Far Electric")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_nearby_hides_phone(self):
        page = self.client.get("/api/providers/nearby/", {"lat": 23, "lng": 72.5, "max_km": 2})
        self.assertEqual(len(page.json()), 2)
        self.assertNotContains(page, "00000000")
        self.assertEqual(self.client.get("/api/providers/nearby/", {"lat": "x"}).status_code, 400)

    def test_api_booking(self):
        data = {"provider": self.ravis.pk, "date": TODAY, "hour": 9, "message": "Fan repair"}
        page = self.client.post("/api/bookings/", data)
        self.assertEqual(page.status_code, 201)
        self.assertEqual((page.json()["status"], page.json()["phone"]), ("requested", ""))
        self.assertEqual(self.client.post("/api/bookings/", data).status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/providers/").status_code, 403)
''')
    kit.error_pages(o)

LESSON = k.t(kit.lesson19(18,
    analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
    code=[("services_app/tests.py", "def test_one_review_is_not_enough", 3, "Test the logic", ["(5 + 9) / 4 = 3.5, as we calculated by hand.", "More good reviews must give a higher number."]),
          ("services_app/tests.py", "def test_review_only_after_completed_booking", 10, "Test the review rule", ["The first review is refused, because the work is not completed.", "The third try is refused, because one review is already saved."]),
          ("services_app/tests.py", "def test_same_time_cannot_be_booked_twice", 4, "Test the booking rule", ["The same request is sent two times.", "Only one booking may be in the database."])],
    build=["Write ranking tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test the booking steps and the hidden phone.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    task=["Write 3 tests for the ranking.", "Test that guests are sent to the login page.", "Test that a review needs a completed booking.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the review rule, a test fails"],
    extra="Add a test for a customer who cancels a booking."))
