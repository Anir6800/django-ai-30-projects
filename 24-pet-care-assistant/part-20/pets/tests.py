from datetime import datetime, timedelta
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core import mail
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import CareLog, Pet, Reminder, Species
from .services import ai
from .services.mail import send_reminder_mails
from .services.schedule import add_months, group_name, next_due
from .services.tips import TIPS, TOPICS

CAT = Pet(species="cat", birth_date=timezone.localdate())


def local(year, month, day, hour=9):
    return timezone.make_aware(datetime(year, month, day, hour))


class ScheduleTests(SimpleTestCase):
    def test_groups(self):
        now = local(2025, 6, 10, 12)
        self.assertEqual(group_name(local(2025, 6, 10, 11), now), "Overdue")
        self.assertEqual(group_name(local(2025, 6, 10, 23), now), "Today")
        self.assertEqual(group_name(local(2025, 6, 11, 0), now), "Next 7 days")
        self.assertEqual(group_name(local(2025, 6, 18), now), "Later")

    def test_short_months(self):
        self.assertEqual(add_months(local(2025, 1, 31), 1), local(2025, 2, 28))
        self.assertEqual(add_months(local(2024, 1, 31), 1), local(2024, 2, 29))
        self.assertEqual(add_months(local(2025, 12, 15), 1), local(2026, 1, 15))

    def test_monthly_series_returns_to_day_31(self):
        start = local(2025, 1, 31)
        self.assertEqual(next_due(start, "monthly", local(2025, 2, 28)), local(2025, 3, 31))

    def test_late_daily_reminder_jumps_to_the_future(self):
        start, now = local(2025, 6, 1), local(2025, 6, 10, 12)
        self.assertEqual(next_due(start, "daily", now), local(2025, 6, 11))


@override_settings(GEMINI_API_KEY="")
class AiTests(SimpleTestCase):
    def test_demo_mode_without_key(self):
        tips, source = ai.care_tips(CAT, "food")
        self.assertEqual(source, "demo")
        self.assertIn("Give food that is made for cats", tips[0])

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("pets.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Hello from AI"}]}
        ]}
        self.assertEqual(ai.care_tips(CAT, "food"), (["Hello from AI"], "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("pets.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("pets.services.ai", "WARNING"):
            self.assertEqual(ai.care_tips(CAT, "food")[1], "demo")

    def test_tips_exist_for_every_pet_and_topic(self):
        for species in Species.values:
            for topic, _ in TOPICS:
                self.assertEqual(len(TIPS[(species, topic)]), 3)


class DemoData:
    """Asha has a dog with one daily reminder that is one hour late. Ravi is another user."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", "asha@example.com", "demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.pet = Pet.objects.create(owner=self.asha, name="Tiger", species="dog",
                                      birth_date="2023-01-10", weight=12)
        self.late = timezone.now() - timedelta(hours=1)
        self.reminder = Reminder.objects.create(
            pet=self.pet, kind="food", title="Morning meal", due_at=self.late, repeat="daily")
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        pages = [reverse(name) for name in ["home", "about", "pet_list", "pet_create", "history",
                                            "reminder_list", "email_settings", "dashboard"]]
        pages += [reverse(name, args=[self.pet.pk])
                  for name in ["pet_detail", "pet_tips", "reminder_create"]]
        for page in pages:
            with self.subTest(page=page):
                self.assertEqual(self.client.get(page).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["pet_create", "reminder_list", "history", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_done_moves_the_date_and_saves_history(self):
        self.client.post(reverse("reminder_done", args=[self.reminder.pk]))
        self.reminder.refresh_from_db()
        self.assertEqual(self.reminder.due_at, self.late + timedelta(days=1))
        self.assertEqual(CareLog.objects.get().title, "Morning meal")

    def test_other_users_see_nothing(self):
        self.client.force_login(self.ravi)
        page = self.client.get(reverse("pet_detail", args=[self.pet.pk]))
        self.assertEqual(page.status_code, 404)
        page = self.client.post(reverse("reminder_done", args=[self.reminder.pk]))
        self.assertEqual(page.status_code, 404)
        self.assertNotContains(self.client.get(reverse("reminder_list")), "Morning meal")

    def test_wrong_dates_are_refused(self):
        data = {"kind": "food", "title": "Meal", "due_at": "2020-01-01T10:00", "repeat": "none"}
        page = self.client.post(reverse("reminder_create", args=[self.pet.pk]), data)
        self.assertContains(page, "a time in the future")
        tomorrow = timezone.localdate() + timedelta(days=1)
        data = {"name": "Baby", "species": "cat", "birth_date": tomorrow, "weight": 1}
        page = self.client.post(reverse("pet_create"), data)
        self.assertContains(page, "cannot be in the future")

    def test_vet_note_is_always_visible(self):
        page = self.client.post(reverse("pet_tips", args=[self.pet.pk]), {"topic": "food"})
        self.assertContains(page, "Demo mode")
        self.assertContains(page, "call a vet")

    def test_one_mail_for_each_due_date(self):
        self.assertEqual(send_reminder_mails(timezone.now()), 1)
        self.assertIn("Morning meal for Tiger", mail.outbox[0].body)
        self.assertEqual(send_reminder_mails(timezone.now()), 0)  # not twice


class ApiTests(DemoData, TestCase):
    def test_api_done(self):
        page = self.client.post(f"/api/reminders/{self.reminder.pk}/done/")
        self.assertEqual((page.status_code, page.json()["finished"]), (200, False))

    def test_api_is_private(self):
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get("/api/pets/").json()["count"], 0)
        data = {"pet": self.pet.pk, "kind": "food", "title": "X", "due_at": self.late}
        self.assertEqual(self.client.post("/api/reminders/", data).status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/pets/").status_code, 403)
