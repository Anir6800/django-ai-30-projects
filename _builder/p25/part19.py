from common import L19, error_pages
from text import K


def code(o):
    o = K.ops(o)
    o.write("notebook/tests.py", '''
from datetime import date
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import PlannedMeal, Recipe, ShoppingList
from .services import ideas
from .services.plan import week_start
from .services.shopping import combine, show_amount, word_key

MONDAY = date(2026, 6, 1)
STEPS = "Cook everything until it is soft."


def make_recipe(title, foods, servings=2, owner=None):
    recipe = Recipe.objects.create(title=title, servings=servings, steps=STEPS, owner=owner)
    for amount, unit, name in foods:
        recipe.ingredients.create(amount=amount, unit=unit, name=name)
    return recipe


class LogicTests(SimpleTestCase):
    def test_words_with_s_are_the_same(self):
        self.assertEqual(word_key("Tomatoes "), word_key("tomato"))
        self.assertEqual(word_key("onions"), word_key("Onion"))

    def test_amounts_are_easy_to_read(self):
        self.assertEqual(show_amount(1500, "weight"), "1.5 kg")
        self.assertEqual(show_amount(480, "volume"), "2 cup (480 ml)")
        self.assertEqual(show_amount(105, "volume"), "0.5 cup (105 ml)")
        self.assertEqual(show_amount(10, "volume"), "2 tsp")
        self.assertEqual(show_amount(2.5, "count"), "3")

    def test_week_starts_on_monday(self):
        self.assertEqual(week_start("2026-06-07"), MONDAY)
        for wrong in ["", "hello", "0001-01-01"]:
            self.assertEqual(week_start(wrong).weekday(), 0)


class DemoData:
    """Two users, three sample recipes, one private recipe and two planned meals."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.pulao = make_recipe("Pulao", [("1.5", "cup", "rice"), (1, "piece", "onion")], servings=3)
        self.lemon = make_recipe("Lemon Rice", [(1, "cup", "rice"), (1, "piece", "lemon")])
        self.salad = make_recipe("Onion Salad", [(3, "piece", "onions"), (1, "tsp", "salt")])
        self.private = make_recipe("Secret Dal", [(1, "cup", "dal")], owner=self.ravi)
        for recipe, servings in [(self.pulao, 6), (self.lemon, 4)]:
            PlannedMeal.objects.create(owner=self.asha, date=MONDAY, recipe=recipe, servings=servings)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class ShoppingTests(DemoData, TestCase):
    def test_same_food_is_added_for_all_people(self):
        rows = combine(self.asha.planned_meals.all())
        items = {row["name"]: row["amount"] for row in rows}
        self.assertEqual(items, {"rice": "5 cup (1200 ml)", "onion": "2", "lemon": "2"})

    def test_weight_and_volume_stay_separate(self):
        flour = make_recipe("Roti", [(200, "g", "rice"), (1, "cup", "rice")])
        self.assertEqual(len(combine([PlannedMeal(recipe=flour, servings=2)])), 2)

    def test_list_is_saved_and_ticked(self):
        page = self.client.post(reverse("shopping_save"), {"week": "2026-06-03"}, follow=True)
        self.assertContains(page, "5 cup")
        saved = ShoppingList.objects.get()
        ids = [item.pk for item in saved.items.all()]
        self.client.post(reverse("shopping_detail", args=[saved.pk]), {"done": ids[:1] + ["x"]})
        self.assertEqual(saved.items.filter(done=True).count(), 1)
        self.client.post(reverse("shopping_detail", args=[saved.pk]), {"done": ids})
        saved.refresh_from_db()
        self.assertTrue(saved.finished)


class IdeaTests(DemoData, TestCase):
    @override_settings(GEMINI_API_KEY="")
    def test_demo_idea_uses_the_notebook(self):
        page = self.client.post(reverse("plan_idea"), {"week": "2026-06-01"})
        self.assertContains(page, "Try Onion Salad from your notebook.")
        self.assertContains(page, "Demo mode")
        self.assertNotContains(page, "Secret Dal")

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("notebook.services.ideas.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Cook kheer"}]}
        ]}
        self.assertEqual(ideas.get_idea(["rice"], []), ("Cook kheer", "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("notebook.services.ideas.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("notebook.services.ideas", "WARNING"):
            self.assertEqual(ideas.get_idea(["rice"], [self.lemon])[1], "demo")


class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "recipe_list", "recipe_create", "plan", "shopping_list", "dashboard"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["recipe_create", "plan", "shopping_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_data_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("recipe_list")), "Secret Dal")
        for name in ["recipe_detail", "recipe_update", "recipe_delete", "recipe_ingredients"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)
        shopping = ShoppingList.objects.create(owner=self.ravi, week=MONDAY)
        page = reverse("shopping_detail", args=[shopping.pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_wrong_amount_is_refused(self):
        mine = make_recipe("My Rice", [], owner=self.asha)
        data = {"ingredients-TOTAL_FORMS": 1, "ingredients-INITIAL_FORMS": 0,
                "ingredients-0-amount": "-2", "ingredients-0-unit": "cup", "ingredients-0-name": "rice"}
        response = self.client.post(reverse("recipe_ingredients", args=[mine.pk]), data)
        self.assertContains(response, "greater than or equal to 0.01")
        self.client.post(reverse("recipe_ingredients", args=[mine.pk]), {**data, "ingredients-0-amount": "2"})
        self.assertEqual(str(mine.ingredients.get()), "rice: 2 cup")

    def test_search_in_ingredients(self):
        response = self.client.get(reverse("recipe_list"), {"q": "lemon"})
        self.assertContains(response, "Lemon Rice", count=1)
        self.assertContains(self.client.get(reverse("recipe_list"), {"q": "pizza"}), "No recipes found.")


class ApiTests(DemoData, TestCase):
    def test_api_plans_a_meal(self):
        data = {"date": "2026-06-02", "meal": "lunch", "recipe": self.salad.pk, "servings": 3}
        self.assertEqual(self.client.post("/api/plan/", data).status_code, 201)
        self.assertEqual(self.asha.planned_meals.count(), 3)
        data["recipe"] = self.private.pk
        self.assertEqual(self.client.post("/api/plan/", data).status_code, 400)

    def test_api_is_private(self):
        meal = self.asha.planned_meals.first()
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.delete(f"/api/plan/{meal.pk}/").status_code, 404)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/recipes/").status_code, 403)
''')
    error_pages(o)


LESSON = K.lesson(L19,
    analogy="Before a big family function you cook a small sample and taste it. If the salt is wrong, you fix it now, not in front of 200 guests. Tests are that small sample.",
    concepts=[("Unit test", "Checks one small function, such as `show_amount`."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
    code=[("notebook/tests.py", "def test_same_food_is_added", 4, "Test the main logic", ["Pulao for 6 needs 3 cups, Lemon Rice for 4 needs 2 cups.", "The list must show 5 cups of rice."]),
          ("notebook/tests.py", "def test_other_users_data", 8, "Test the security", ["Asha must not open Ravi's recipe or shopping list.", "Every page of the recipe is checked."]),
          ("notebook/tests.py", "def test_api_plans_a_meal", 6, "Test the API", ["A correct request gives 201.", "Planning Ravi's private recipe gives 400."])],
    build=["Write logic tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    expected=["The terminal shows `Ran 17 tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
    task=["Write 3 tests for the shopping list logic.", "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the unit conversion, a test fails"],
    extra="Add a test that deletes a planned meal.",
    quiz=[("Which command runs the tests?", "python manage.py test"),
          ("Do tests change your real database?", "No, Django creates a temporary one."),
          ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")])
