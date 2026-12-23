from common import L19, error_pages
from text import K


def code(o):
    o = K.ops(o)
    o.write("outfits/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import City, ClothingItem, Plan
from .services import ai, weather
from .services.stylist import colour_part, make_outfits, needed_warmth

RAINY = {"feels": 27, "rain": 80}
HOT = {"feels": 38, "rain": 0}
COLD = {"feels": 4, "rain": 0}
OUTFIT = {"score": 90, "reasons": [], "items": [{"id": 1, "name": "Blue Shirt", "colour": "blue"}]}


def item(pk, name, kind, warmth, rain_safe=False, colour="black", occasions="office"):
    return ClothingItem(pk=pk, name=name, kind=kind, warmth=warmth, rain_safe=rain_safe,
                        colour=colour, occasions=occasions)


def city():
    return City(name="Mumbai", state="Maharashtra", latitude=19.08, longitude=72.88,
                sample_temperature=27, sample_rain=80)


class StylistTests(SimpleTestCase):
    def setUp(self):
        self.shirt = item(1, "Shirt", "top", 2)
        self.trousers = item(2, "Trousers", "bottom", 1)
        self.coat = item(3, "Coat", "outer", 5)
        self.shoes = item(4, "Leather Shoes", "shoes", 2)
        self.boots = item(5, "Rain Boots", "shoes", 2, rain_safe=True)
        self.umbrella = item(6, "Umbrella", "accessory", 1, rain_safe=True)
        self.items = [self.shirt, self.trousers, self.coat, self.shoes, self.boots, self.umbrella]

    def names(self, day):
        return [i["name"] for i in make_outfits(self.items, day, "office")[0]["items"]]

    def test_cold_days_need_more_warmth(self):
        self.assertEqual([needed_warmth(t) for t in (38, 27, 15, 4)], [2, 3, 6, 11])

    def test_rain_brings_boots_and_umbrella(self):
        self.assertEqual(self.names(RAINY), ["Shirt", "Trousers", "Rain Boots", "Umbrella"])
        self.assertEqual(make_outfits(self.items, RAINY, "office")[0]["score"], 100)

    def test_coat_only_on_cold_days(self):
        self.assertIn("Coat", self.names(COLD))
        self.assertNotIn("Coat", self.names(HOT))

    def test_no_shoes_gives_no_outfit(self):
        self.assertEqual(make_outfits([self.shirt, self.trousers], HOT, "office"), [])

    def test_many_bright_colours_get_no_points(self):
        clothes = [item(1, "A", "top", 1, colour="red"), item(2, "B", "bottom", 1, colour="green")]
        self.assertEqual(colour_part(clothes)[0], 0)


class WeatherTests(SimpleTestCase):
    @patch("outfits.services.weather.requests.get")
    def test_sample_never_uses_the_internet(self, get):
        self.assertEqual(weather.get_weather(city(), "sample")["source"], "sample")
        get.assert_not_called()

    @patch("outfits.services.weather.requests.get")
    def test_live_answer_is_read(self, get):
        get.return_value.json.return_value = {
            "current": {"temperature_2m": 30.4, "apparent_temperature": 34.6},
            "daily": {"precipitation_probability_max": [55]},
        }
        now = weather.get_weather(city(), "live")
        self.assertEqual((now["temperature"], now["feels"], now["rain"], now["source"]),
                         (30, 35, 55, "live"))

    @patch("outfits.services.weather.requests.get", side_effect=requests.ConnectionError)
    def test_no_internet_uses_sample_and_says_so(self, get):
        with self.assertLogs("outfits.services.weather", "WARNING"):
            now = weather.get_weather(city(), "live")
        self.assertEqual((now["source"], now["note"]), ("sample", "Live weather did not answer."))


@override_settings(GEMINI_API_KEY="test-key")
class TipTests(SimpleTestCase):
    @override_settings(GEMINI_API_KEY="")
    def test_demo_mode_without_key(self):
        tip, source = ai.get_tip([OUTFIT], RAINY, "office")
        self.assertEqual(source, "demo")
        self.assertIn("dry pair of socks", tip)

    @patch("outfits.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Iron the shirt"}]}
        ]}
        self.assertEqual(ai.get_tip([OUTFIT], HOT, "office"), ("Iron the shirt", "gemini"))

    @patch("outfits.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("outfits.services.ai", "WARNING"):
            self.assertEqual(ai.get_tip([OUTFIT], HOT, "office")[1], "demo")


class DemoData:
    """Two users, a small sample wardrobe and one private item."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        for n, name, kind in [(1, "Shirt", "top"), (2, "Trousers", "bottom"), (3, "Shoes", "shoes")]:
            item(n, name, kind, 1).save()
        self.private = ClothingItem.objects.create(name="Secret Hat", kind="top", owner=self.ravi)
        self.city = city()
        self.city.save()
        self.client.force_login(self.asha)
        self.wishes = {"city": self.city.pk, "source": "sample", "occasion": "office"}


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "item_list", "item_create", "weather", "wear",
                 "dashboard", "plan_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["item_create", "wear", "dashboard", "plan_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_item_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("item_list")), "Secret Hat")
        for name in ["item_detail", "item_update", "item_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_plan_is_saved_and_private(self):
        response = self.client.post(reverse("wear"), self.wishes, follow=True)
        self.assertContains(response, "Sample weather, not real")
        self.assertContains(response, "Trousers")
        self.assertNotContains(response, "Secret Hat")
        self.client.force_login(self.ravi)
        page = reverse("plan_detail", args=[Plan.objects.get().pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_bad_forms_are_refused(self):
        response = self.client.post(reverse("wear"), {**self.wishes, "city": 999})
        self.assertEqual((response.status_code, Plan.objects.count()), (200, 0))
        data = {"name": "Hot Scarf", "kind": "accessory", "colour": "red", "warmth": 5,
                "occasions": ["home"]}
        self.assertContains(self.client.post(reverse("item_create"), data), "choose warmth 4 or less")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_plan(self):
        response = self.client.post("/api/plans/", {**self.wishes, "only_mine": True})
        self.assertEqual((response.status_code, response.json()["outfits"]), (201, []))
        response = self.client.post("/api/plans/", self.wishes)
        self.assertEqual(response.json()["outfits"][0]["items"][0]["name"], "Shirt")

    def test_api_needs_login(self):
        self.client.logout()
        for address in ["items", "cities", "plans"]:
            self.assertEqual(self.client.get(f"/api/{address}/").status_code, 403)
''')
    error_pages(o)


LESSON = K.lesson(L19,
    analogy="Before you go to an interview, you look in the mirror. A missing button is easy to fix at home, but not at the office door. Tests are the mirror for our code.",
    concepts=[("Unit test", "Checks one small function, such as the needed warmth."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real weather or Gemini service.")],
    code=[("outfits/tests.py", "def test_rain_brings_boots", 3, "Test the logic", ["A rainy day must bring boots and an umbrella.", "This perfect outfit must get 100."]),
          ("outfits/tests.py", "def test_live_answer_is_read", 9, "Test with fake weather", ["The fake answer has the same shape as the real one.", "We check that 34.6 becomes 35."]),
          ("outfits/tests.py", "def test_other_users_item", 5, "Test the security", ["Asha must not see Ravi's private item.", "The list and three pages are checked."])],
    build=["Write stylist tests first, because they are the easiest.", "Add tests for sample, live and broken weather.", "Test the demo tip and a fake Gemini answer.", "Test pages, wrong forms and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    expected=["The terminal shows `Ran 18 tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
    task=["Write 3 tests for the stylist.", "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you change the points, a test fails"],
    extra="Add a test that a festival outfit prefers festival clothes.",
    quiz=[("Which command runs the tests?", "python manage.py test"),
          ("Do tests change your real database?", "No, Django creates a temporary one."),
          ("Why do we mock the weather?", "Tests must be fast and give the same result every day.")])
