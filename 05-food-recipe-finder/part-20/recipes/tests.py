import json
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import FoodProfile, FoodSearch, Ingredient, Recipe
from .services import ideas
from .services.finder import build_index, find_recipes, split_names

FOODS = [
    Ingredient(name="rice", category="grain"),
    Ingredient(name="onion", category="vegetable"),
    Ingredient(name="yogurt", aliases="curd, dahi", diet="veg", allergens="dairy"),
    Ingredient(name="peanuts", aliases="groundnut", allergens="peanut"),
    Ingredient(name="chicken", category="protein", diet="nonveg"),
    Ingredient(name="salt", category="staple"),
]
INDEX = build_index(FOODS)


def recipe(title, foods, diet="vegan"):
    return Recipe(title=title, ingredients="\n".join(foods), diet=diet, minutes=20)


def fake_answer(idea):
    text = json.dumps(idea)
    return {"steps": [{"type": "model_output", "content": [{"type": "text", "text": text}]}]}


class FinderTests(SimpleTestCase):
    def setUp(self):
        self.profile = FoodProfile(diet="nonveg", allergies=[], staples="salt")

    def find(self, text, *recipes):
        return find_recipes(text, self.profile, recipes, FOODS)

    def test_names_are_cleaned(self):
        self.assertEqual(split_names("Rice, Onions,,\ndahi - 1 cup"), ["rice", "onions", "dahi"])

    def test_score_and_missing_food(self):
        found = self.find("rice, onions", recipe("Mix", ["rice - 1 cup", "onion", "peanuts", "salt"]))
        self.assertEqual(found["results"][0]["score"], 67)
        self.assertEqual(found["results"][0]["missing"], ["peanuts"])

    def test_other_names_match(self):
        found = self.find("dahi", recipe("Raita", ["curd - 1 cup"], "veg"))
        self.assertEqual(found["results"][0]["score"], 100)

    def test_diet_uses_the_strictest_food(self):
        self.profile.diet = "veg"
        # The recipe says vegan by mistake, but it has chicken in it.
        found = self.find("rice", recipe("Wrong label", ["rice", "chicken"]))
        self.assertEqual((found["results"], found["hidden"]["diet"]), ([], 1))

    def test_allergy_hides_known_and_unknown_food(self):
        self.profile.allergies = ["peanut"]
        nuts = recipe("A", ["rice", "groundnut"])
        strange = recipe("B", ["rice", "magic powder"])
        found = self.find("rice", nuts, strange)
        self.assertEqual(found["results"], [])
        self.assertEqual((found["hidden"]["allergy"], found["hidden"]["unknown"]), (1, 1))


@override_settings(GEMINI_API_KEY="test-key")
class IdeaTests(SimpleTestCase):
    good = {"title": "Onion rice", "minutes": 20, "ingredients": ["1 cup rice"], "steps": ["Cook."]}
    profile = FoodProfile(diet="vegan", allergies=["peanut"])

    @override_settings(GEMINI_API_KEY="")
    def test_demo_idea_leaves_out_forbidden_food(self):
        idea, source = ideas.get_idea(["rice", "onion", "chicken", "peanuts"], self.profile, INDEX)
        self.assertEqual(source, "demo")
        self.assertEqual(idea["ingredients"], ["onion", "rice", "oil", "salt"])

    @patch("recipes.services.ideas.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = fake_answer(self.good)
        self.assertEqual(ideas.get_idea(["rice"], self.profile, INDEX), (self.good, "gemini"))

    @patch("recipes.services.ideas.requests.post")
    def test_unsafe_gemini_answer_is_not_used(self, post):
        bad = {**self.good, "steps": ["Add roasted groundnuts on top."]}
        post.return_value.json.return_value = fake_answer(bad)
        with self.assertLogs("recipes.services.ideas", "WARNING"):
            self.assertEqual(ideas.get_idea(["rice"], self.profile, INDEX)[1], "demo")

    @patch("recipes.services.ideas.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("recipes.services.ideas", "WARNING"):
            self.assertEqual(ideas.get_idea(["rice"], self.profile, INDEX)[1], "demo")


class DemoData:
    """Two users, the foods above and two recipes. One recipe is private."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        for food in FOODS:
            Ingredient.objects.create(name=food.name, aliases=food.aliases, diet=food.diet,
                                      category=food.category, allergens=food.allergens)
        self.sample = Recipe.objects.create(title="Onion Rice", ingredients="rice\nonion", steps="Cook.")
        self.private = Recipe.objects.create(
            title="Secret Rice", ingredients="rice\nsalt", steps="Cook.", owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "recipe_list", "recipe_create", "kitchen", "find",
                 "dashboard", "search_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["recipe_create", "kitchen", "find", "dashboard", "search_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_recipe_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("recipe_list")), "Secret Rice")
        for name in ["recipe_detail", "recipe_update", "recipe_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_search_is_saved_and_private(self):
        response = self.client.post(reverse("find"), {"ingredients": "rice"}, follow=True)
        self.assertContains(response, "50%")
        self.assertNotContains(response, "Secret Rice")
        self.client.force_login(self.ravi)
        page = reverse("search_detail", args=[FoodSearch.objects.get().pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_bad_forms_are_refused(self):
        response = self.client.post(reverse("find"), {"ingredients": " , ,"})
        self.assertContains(response, "Type at least one ingredient.")
        data = {"title": "X", "diet": "veg", "minutes": 0, "servings": 1, "ingredients": "rice", "steps": "Cook"}
        response = self.client.post(reverse("recipe_create"), data)
        self.assertContains(response, "Write at least 2 ingredients")
        self.assertContains(response, "Please enter 1 to 600 minutes.")

    def test_search_and_filter(self):
        self.assertContains(self.client.get(reverse("recipe_list"), {"q": "onion"}), "Onion Rice")
        self.assertContains(self.client.get(reverse("recipe_list"), {"diet": "egg"}), "No recipes found.")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_search_with_allergy_rule(self):
        FoodProfile.objects.create(owner=self.asha, allergies=["dairy"])
        Recipe.objects.create(title="Curd Rice", ingredients="rice\ncurd", steps="Mix.")
        response = self.client.post("/api/searches/", {"ingredients": "rice, curd"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual([r["title"] for r in response.json()["results"]], ["Onion Rice"])

    def test_api_hides_private_recipes(self):
        self.assertNotContains(self.client.get("/api/recipes/"), "Secret Rice")
        self.assertEqual(self.client.get(f"/api/recipes/{self.private.pk}/").status_code, 404)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/searches/").status_code, 403)
