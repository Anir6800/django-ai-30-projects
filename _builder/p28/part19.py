import kit
from text import k

def code(o):
    o = k.ops(o)
    o.write("parking/tests.py", '''
from datetime import date, timedelta
from types import SimpleNamespace

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking, ParkingArea
from .services.availability import HOUR, book, free_by_hour, free_slots, make_start, overlaps
from .services.nearby import find_areas
from .services.predict import compare_methods, nearest_neighbours, simple_average

TOMORROW = timezone.localdate() + timedelta(days=1)
TEN = make_start(TOMORROW, 10)


class LogicTests(SimpleTestCase):
    def test_overlap(self):
        self.assertTrue(overlaps(10, 12, 11, 13))
        self.assertTrue(overlaps(10, 14, 11, 12))  # one period inside the other
        self.assertFalse(overlaps(10, 12, 12, 13))  # the slot is free again at 12

    def test_predictions(self):
        def record(day, hour, percent):  # 1 January 2024 was a Monday
            return SimpleNamespace(date=date(2024, 1, day), hour=hour, percent=percent)

        records = [record(1, 9, 80), record(8, 9, 60), record(2, 9, 40), record(6, 9, 10)]
        self.assertEqual(simple_average(records, 0, 9), 70)  # only the two Mondays
        self.assertEqual(nearest_neighbours(records, 0, 9, k=3), 60)  # no Saturday

    def test_error_is_zero_when_every_day_is_the_same(self):
        first = date(2024, 1, 1)
        records = [SimpleNamespace(date=first + timedelta(days=n), hour=9, percent=50)
                   for n in range(28)]
        self.assertEqual(set(compare_methods(records).values()), {0})


class DemoData:
    """Ravi owns an area with one car slot and two bike slots. Asha wants to park."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.area = ParkingArea.objects.create(
            owner=self.ravi, name="Small Parking", address="Testpur", lat=23.0, lng=72.5,
            price_per_hour=20, car_slots=1, bike_slots=2)
        self.area.make_slots()
        self.client.force_login(self.asha)

    def book(self, user=None, start=TEN, hours=2, vehicle="car"):
        user = user or self.asha
        return book(user, self.area, vehicle, start, start + hours * HOUR, "GJ01XX0001")


class BookingTests(DemoData, TestCase):
    def test_same_slot_cannot_be_booked_twice(self):
        booking = self.book()
        self.assertEqual((booking.slot.name, booking.price), ("C1", 40))
        self.assertIsNone(self.book(self.ravi, start=TEN + HOUR))
        self.assertIsNotNone(self.book(self.ravi, start=TEN + 2 * HOUR))  # right after it

    def test_cancelled_slot_is_free_again(self):
        booking = self.book()
        self.client.post(reverse("booking_cancel", args=[booking.pk]))
        self.assertEqual(free_slots(self.area, TEN, TEN + HOUR).count(), 3)

    def test_started_booking_cannot_be_cancelled(self):
        booking = self.book(start=timezone.now() - HOUR)
        self.client.post(reverse("booking_cancel", args=[booking.pk]))
        booking.refresh_from_db()
        self.assertFalse(booking.cancelled)

    def test_free_by_hour(self):
        self.book()
        rows = free_by_hour(self.area, TEN - HOUR, count=4)
        self.assertEqual([row["car"] for row in rows], [1, 0, 0, 1])
        self.assertEqual([row["bike"] for row in rows], [2, 2, 2, 2])

    def test_search_shows_full_area(self):
        self.book()
        result = find_areas(23.01, 72.5, 5, "car", TEN, TEN + HOUR)[0]
        self.assertEqual((result["free"], result["km"]), (0, 1.1))
        self.assertEqual(find_areas(24.0, 72.5, 5, "car", TEN, TEN + HOUR), [])


class PageTests(DemoData, TestCase):
    def send(self, **changes):
        data = {"vehicle": "car", "date": TOMORROW, "hour": 10, "hours": 2,
                "vehicle_number": "gj01 xx 0001", **changes}
        return self.client.post(reverse("booking_create", args=[self.area.pk]), data, follow=True)

    def test_every_page_opens(self):
        pages = [reverse(name) for name in ["home", "about", "area_list", "area_create", "find",
                                            "booking_list", "dashboard"]]
        pages += [reverse(name, args=[self.area.pk]) for name in ["area_detail", "area_busy"]]
        for page in pages:
            with self.subTest(page=page):
                self.assertEqual(self.client.get(page).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["area_create", "booking_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_booking_page(self):
        self.assertContains(self.send(), "GJ01XX0001")  # the ticket
        self.assertContains(self.send(), "No slot is free at this time")

    def test_wrong_input_is_refused(self):
        self.assertContains(self.send(date=TOMORROW - timedelta(days=2)), "This time is over")
        self.assertContains(self.send(vehicle_number="HELLO"), "a number like GJ01AB1234")
        self.assertEqual(Booking.objects.count(), 0)

    def test_vehicle_number_is_private(self):
        booking = self.book()
        page = reverse("area_bookings", args=[self.area.pk])
        self.assertEqual(self.client.get(page).status_code, 404)
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(page).status_code, 200)
        page = reverse("booking_detail", args=[booking.pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_owner_cannot_remove_slots_or_booked_area(self):
        self.book()
        self.client.force_login(self.ravi)
        data = {"name": "Small Parking", "address": "Testpur", "lat": 23, "lng": 72.5,
                "price_per_hour": 20, "car_slots": 0, "bike_slots": 2}
        page = self.client.post(reverse("area_update", args=[self.area.pk]), data)
        self.assertContains(page, "you cannot remove them")
        self.client.post(reverse("area_delete", args=[self.area.pk]))
        self.assertTrue(ParkingArea.objects.filter(pk=self.area.pk).exists())


class ApiTests(DemoData, TestCase):
    def test_api_booking(self):
        data = {"area": self.area.pk, "vehicle": "car", "start": TEN.isoformat(), "hours": 2,
                "vehicle_number": "GJ01XX0001"}
        self.assertEqual(self.client.post("/api/bookings/", data).status_code, 201)
        self.assertEqual(self.client.post("/api/bookings/", data).status_code, 409)
        data["start"] = (TEN + timedelta(minutes=20)).isoformat()
        self.assertEqual(self.client.post("/api/bookings/", data).status_code, 400)

    def test_api_is_private(self):
        self.book(self.ravi)
        self.assertEqual(self.client.get("/api/bookings/").json()["count"], 0)
        self.client.logout()
        self.assertEqual(self.client.get("/api/areas/").status_code, 403)
''')
    kit.error_pages(o)

LESSON = k.t(kit.lesson19(16,
    analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
    concepts=[("Unit test", "Checks one small function."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("setUp", "Runs before every test and creates fresh data for it.")],
    code=[("parking/tests.py", "def test_overlap", 4, "Test the overlap rule", ["Simple numbers are enough to test the rule.", "The last line checks the edge: 12 and 12."]),
          ("parking/tests.py", "def test_same_slot_cannot_be_booked_twice", 5, "Test the booking", ["2 hours at Rs 20 cost Rs 40.", "`None` means the area was full."]),
          ("parking/tests.py", "def test_predictions", 7, "Test the predictions", ["(80 + 60) / 2 = 70 for the two Mondays.", "(80 + 60 + 40) / 3 = 60 for the 3 nearest hours."])],
    build=["Write logic tests first, because they are the easiest.", "Test that a slot cannot be booked twice.", "Test wrong input and private pages.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
              ("A test works today but fails tomorrow", "Do not write fixed dates for bookings. Use tomorrow's date."),
              ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")],
    task=["Write 3 tests for the overlap rule and the prediction.", "Test that guests are sent to the login page.", "Test that the last slot can be booked only once.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you change `<` to `<=` in overlaps, a test fails"],
    quiz=[("Which command runs the tests?", "python manage.py test"),
          ("Do tests change your real database?", "No, Django creates a temporary one."),
          ("Why do we test the edge 12:00 and 12:00?", "Most mistakes with time happen at the edges.")],
    extra="Add a test for a booking that is more than 30 days away."))
