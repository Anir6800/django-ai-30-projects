import kit
from text import k

def code(o):
    o = k.ops(o)
    o.write("donors/tests.py", '''
from datetime import timedelta
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Area, ContactRequest, Donor, Need
from .services import ai
from .services.contact import matches_for
from .services.matching import CAN_RECEIVE, can_donate_by

TODAY = timezone.localdate()


def days_ago(days):
    return TODAY - timedelta(days=days)


class RuleTests(SimpleTestCase):
    def test_o_negative_gives_to_everyone(self):
        for patient, givers in CAN_RECEIVE.items():
            with self.subTest(patient=patient):
                self.assertIn("O-", givers)
        self.assertEqual(CAN_RECEIVE["O-"], ["O-"])

    def test_rest_period(self):
        self.assertTrue(can_donate_by(Donor(last_donation=None), TODAY))
        self.assertTrue(can_donate_by(Donor(last_donation=days_ago(90)), TODAY))
        self.assertFalse(can_donate_by(Donor(last_donation=days_ago(89)), TODAY))
        woman = Donor(last_donation=days_ago(100), gap_days=120)
        self.assertFalse(can_donate_by(woman, TODAY))

    def test_short_name(self):
        self.assertEqual(Donor(name="Ravi Kumar Shah").short_name, "Ravi S.")
        self.assertEqual(Donor(name="Ravi").short_name, "Ravi")


''' + kit.ai_tests('ai.get_message(Need(blood_group="B+", needed_by=TODAY))', "B+").lstrip() + '''

class DemoData:
    """Asha needs blood. Ravi is a donor with an account. The others are sample donors."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        near = Area.objects.create(name="Near", city="Testpur", lat=23.01, lng=72.50)
        far = Area.objects.create(name="Far", city="Testpur", lat=24.00, lng=72.50)

        def donor(name, group, area, **details):
            return Donor.objects.create(name=name, blood_group=group, area=area,
                                        phone="0000000001", consent=True, **details)

        self.donor = donor("Ravi Shah", "O-", near, owner=self.ravi)
        self.sample = donor("Tara Test", "A+", near)
        donor("Distant Test", "A+", far)
        donor("Tired Test", "A+", near, last_donation=days_ago(10))
        donor("Busy Test", "A+", near, available=False)
        donor("Wrong Test", "B+", near)
        self.need = Need.objects.create(owner=self.asha, blood_group="A+", hospital="City Hospital",
                                        lat=23.0, lng=72.5, needed_by=TODAY)
        self.client.force_login(self.asha)

    def ask(self, donor):
        return self.client.post(reverse("request_create", args=[self.need.pk, donor.pk]), follow=True)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_matching(self):
        names = [match["donor"].short_name for match in matches_for(self.need)]
        self.assertEqual(names, ["Tara T.", "Ravi S."])  # same group first

    def test_every_page_opens(self):
        for name in ["home", "about", "donor_list", "donor_create", "need_list", "need_create",
                     "request_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["donor_list", "need_create", "request_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_phone_is_hidden_until_yes(self):
        self.assertNotContains(self.ask(self.donor), self.donor.phone)
        item = ContactRequest.objects.get()
        self.client.force_login(self.ravi)
        self.client.post(reverse("request_answer", args=[item.pk]), {"answer": "yes"})
        self.client.force_login(self.asha)
        page = self.client.get(reverse("need_detail", args=[self.need.pk]))
        self.assertContains(page, self.donor.phone)

    def test_only_the_donor_can_answer(self):
        self.ask(self.donor)
        item = ContactRequest.objects.get()
        address = reverse("request_answer", args=[item.pk])
        self.assertEqual(self.client.post(address, {"answer": "yes"}).status_code, 404)

    def test_cannot_ask_a_donor_who_does_not_match(self):
        wrong = Donor.objects.get(name="Wrong Test")
        self.assertEqual(self.ask(wrong).status_code, 404)

    def test_other_users_need_is_hidden(self):
        self.client.force_login(self.ravi)
        address = reverse("need_detail", args=[self.need.pk])
        self.assertEqual(self.client.get(address).status_code, 404)

    def test_wrong_input_is_refused(self):
        response = self.client.post(reverse("donor_create"), {
            "name": "Asha", "blood_group": "O+", "area": self.donor.area_id, "phone": "123",
            "gap_days": 90, "last_donation": TODAY + timedelta(days=1)})
        for text in ["10-digit phone number", "in the future", "only with your permission"]:
            self.assertContains(response, text)

    def test_search(self):
        page = self.client.get(reverse("donor_list"), {"q": "near", "group": "B+"})
        self.assertContains(page, "Wrong T.")
        self.assertNotContains(page, "Tara T.")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_never_shows_phone_or_full_name(self):
        page = self.client.get("/api/donors/")
        self.assertContains(page, "Ravi S.")
        self.assertNotContains(page, "0000000001")
        self.assertNotContains(page, "Ravi Shah")

    def test_api_matches(self):
        page = self.client.get(f"/api/needs/{self.need.pk}/matches/")
        self.assertEqual(len(page.json()), 2)
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(f"/api/needs/{self.need.pk}/matches/").status_code, 404)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/donors/").status_code, 403)
''')
    kit.error_pages(o)

LESSON = k.t(kit.lesson19(18,
    analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
    code=[("donors/tests.py", "def test_rest_period", 6, "Test the logic", ["Day 90 is allowed and day 89 is not.", "Always test the exact limit."]),
          ("donors/tests.py", "def test_phone_is_hidden_until_yes", 8, "Test the privacy", ["First the phone must be hidden.", "Ravi says yes. Only then can Asha see it."]),
          ("donors/tests.py", "def test_matching", 3, "Test the full matching", ["The test data has a far, a tired, a busy and a wrong donor.", "Only two donors are correct."])],
    build=["Write tests for the blood group table first.", "Add tests for demo mode and a fake Gemini answer.", "Test that the phone number is hidden.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    task=["Write 3 tests for the matching rules.", "Test that guests are sent to the login page.", "Test that the phone is hidden until the donor says yes.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the rest period rule, a test fails"],
    extra="Add a test for a donor who says no."))
