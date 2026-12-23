from common import *


def code(o):
    o.write("expenses/tests.py", '''
from datetime import date
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Expense, Report
from .services import ai
from .services.csv_import import read_csv
from .services.insights import month_insights, percent

NOVEMBER = date(2026, 11, 1)
CSV = b"""date,category,note,amount
2026-11-05,food,Groceries,500
05/10/2026,FOOD,Groceries,"1,250.50"
2026-11-07,games,Chess set,300
yesterday,food,Tea,20
2026-11-08,food,Tea,-20
2026-11-09,food,Tea,NaN
"""


class CsvTests(SimpleTestCase):
    def test_good_and_bad_rows(self):
        rows, problems = read_csv(CSV)
        self.assertEqual([str(row["amount"]) for row in rows], ["500.00", "1250.50", "300.00"])
        self.assertEqual(rows[1]["date"], date(2026, 10, 5))
        self.assertEqual(rows[2]["category"], "other")  # "games" is not in our list
        self.assertEqual([text.split(":")[0] for text in problems], ["Line 5", "Line 6", "Line 7"])

    def test_wrong_files(self):
        many = b"date,category,note,amount\\n" + b"2026-11-01,food,Tea,20\\n" * 501
        for data in [b"", b"name,price\\nTea,20", b"\\xff\\xfe\\x00", many]:
            with self.subTest(data=data[:20]), self.assertRaises(ValueError):
                read_csv(data)


class DemoData:
    """Two users. Asha has four months of food and one very big food expense."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        for month, amount in [(8, 100), (9, 100), (10, 100), (11, 150)]:
            self.add(self.asha, "Groceries", amount, month)
        self.party = self.add(self.asha, "Birthday party", 350, 11)
        self.private = self.add(self.ravi, "Secret gift", 900, 11)
        self.client.force_login(self.asha)

    def add(self, owner, note, amount, month):
        day = date(2026, month, 10)
        return Expense.objects.create(
            owner=owner, note=note, category="food", amount=amount, date=day)


class InsightTests(DemoData, TestCase):
    def test_percent(self):
        self.assertEqual(percent(50, 200), 25)
        self.assertIsNone(percent(50, 0))

    def test_change_from_last_month(self):
        data = month_insights(self.asha, NOVEMBER)
        self.assertEqual((data["total"], data["previous"], data["change"]), (500, 100, 400))

    def test_first_month_has_no_change(self):
        self.assertIsNone(month_insights(self.asha, date(2026, 8, 1))["change"])

    def test_unusual_expense(self):
        found = month_insights(self.asha, NOVEMBER)["unusual"]
        self.assertEqual([item["note"] for item in found], ["Birthday party"])
        # Ravi has only one expense, so we cannot say what is usual for him.
        self.assertEqual(month_insights(self.ravi, NOVEMBER)["unusual"], [])

    def test_budget(self):
        self.asha.budgets.create(category="food", amount=400)
        data = month_insights(self.asha, NOVEMBER)
        self.assertTrue(data["over_budget"])
        self.assertEqual(data["categories"][0]["used"], 125)


@override_settings(GEMINI_API_KEY="test-key")
class TipTests(DemoData, TestCase):
    def tips(self):
        return ai.saving_tips(month_insights(self.asha, NOVEMBER))

    @override_settings(GEMINI_API_KEY="")
    def test_demo_mode_without_key(self):
        text, source = self.tips()
        self.assertEqual(source, "demo")
        self.assertIn("Food grew the most: Rs. 400", text)

    @patch("expenses.services.ai.requests.post")
    def test_gemini_gets_only_totals(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "- Cook at home"}]}
        ]}
        self.assertEqual(self.tips(), ("- Cook at home", "gemini"))
        prompt = post.call_args.kwargs["json"]["input"]
        self.assertIn("Food: 500 rupees", prompt)
        self.assertNotIn("Birthday party", prompt)

    @patch("expenses.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("expenses.services.ai", "WARNING"):
            self.assertEqual(self.tips()[1], "demo")


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "expense_list", "expense_create", "import_csv",
                     "insights", "budgets", "report_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["expense_create", "import_csv", "insights", "budgets", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_expense_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("expense_list")), "Secret gift")
        for name in ["expense_detail", "expense_update", "expense_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_same_file_is_not_saved_twice(self):
        for _ in range(2):
            file = SimpleUploadedFile("my.csv", CSV)
            response = self.client.post(reverse("import_csv"), {"file": file}, follow=True)
        self.assertContains(response, "0 new expenses, 3 already saved.")
        self.assertEqual(self.asha.expenses.count(), 8)

    def test_wrong_input_is_refused(self):
        data = {"note": "Tea", "category": "food", "amount": "0", "date": "2026-11-01"}
        response = self.client.post(reverse("expense_create"), data)
        self.assertContains(response, "Please enter 0.01")
        response = self.client.get(reverse("insights"), {"month": "2030-01"})
        self.assertContains(response, "Select a valid choice")
        file = SimpleUploadedFile("photo.png", b"123")
        response = self.client.post(reverse("import_csv"), {"file": file})
        self.assertContains(response, "Please choose a .csv file.")

    def test_report_is_a_private_copy(self):
        self.client.post(reverse("insights"), {"month": "2026-11"})
        self.party.delete()
        page = reverse("report_detail", args=[Report.objects.get().pk])
        self.assertContains(self.client.get(page), "Birthday party")
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(page).status_code, 404)


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_report(self):
        response = self.client.post("/api/reports/", {"month": "2026-11-15"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["month"], "2026-11-01")

    def test_api_rules(self):
        """Only own expenses, only months with data, and no guests."""
        self.assertEqual(self.client.get("/api/expenses/").json()["count"], 5)
        response = self.client.post("/api/reports/", {"month": "2030-01-01"})
        self.assertEqual(response.status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/expenses/").status_code, 403)
''')
    error_pages(o)


LESSON = lesson19("monthly calculation",
    code=[("expenses/tests.py", "def test_change_from_last_month", 3, "Test the logic", ["November has 150 + 350 = 500 and October has 100.", "That is 400% more."]),
          ("expenses/tests.py", "def test_unusual_expense", 5, "Test both sides", ["Asha's party must be found.", "Ravi has too few expenses, so nothing may be found."]),
          ("expenses/tests.py", "def test_other_users_expense_is_hidden", 5, "Test the security", ["Asha must not see Ravi's gift.", "The list, detail, edit and delete pages are all checked."])],
    extra="Add a test for a CSV file with an empty note.")
code, LESSON = part(code, LESSON)
