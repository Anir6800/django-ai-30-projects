from common import TEST_HEAD, TEST_PHOTO, error_pages, lesson19
from text import P

def code(o):
    o.write("plantid/tests.py", TEST_HEAD + '''
from .models import Identification, LeafPhoto, Plant, PlantType
from .services import ai
from .services.identify import find_matches, get_confidence
from .services.leaf_colour import read_colour
from .services.photos import make_copy, open_photo

DARK, LIGHT, RED = (40, 100, 45), (100, 180, 60), (180, 40, 40)
HIBISCUS = {"leaf_shape": "oval", "leaf_edge": "toothed", "leaf_size": "medium",
            "leaf_smell": "no", "leaf_colour": "dark"}
MINT = {"leaf_shape": "oval", "leaf_edge": "toothed", "leaf_size": "small",
        "leaf_smell": "yes", "leaf_colour": "light"}
''' + TEST_PHOTO + '''

def make_leaf(colour):
    """A coloured leaf (a simple box) on a grey table."""
    photo = Image.new("RGB", (400, 400), (140, 145, 150))
    photo.paste(colour, (100, 100, 300, 300))
    return photo


class LogicTests(SimpleTestCase):
    def setUp(self):
        self.hibiscus = Plant(name="Hibiscus", **HIBISCUS)
        self.mint = Plant(name="Mint", **MINT)
        self.plants = [self.mint, self.hibiscus]

    def test_leaf_colour_is_read(self):
        for colour, name in [(DARK, "dark"), (LIGHT, "light"), (RED, "other")]:
            self.assertEqual(read_colour(make_leaf(colour)), name)
        self.assertEqual(read_colour(Image.new("RGB", (300, 300), "grey")), "")

    def test_all_facts_equal_gives_100(self):
        best, second = find_matches(HIBISCUS, self.plants)
        self.assertEqual((best["plant"], best["score"]), (self.hibiscus, 100))
        self.assertEqual((second["score"], second["reasons"]), (60, "shape, edge"))
        self.assertEqual(get_confidence([best, second]), "good")

    def test_not_sure_gives_no_points(self):
        nothing = dict.fromkeys(HIBISCUS, "")
        self.assertEqual(find_matches(nothing, self.plants), [])
        self.assertEqual(get_confidence([]), "low")

    def test_two_close_plants_are_not_good(self):
        self.assertEqual(get_confidence([{"score": 100}, {"score": 90}]), "fair")

    def test_copy_has_no_hidden_data(self):
        exif = Image.Exif()
        exif[271] = "Phone maker"  # 271 is the tag for the maker of the camera
        photo = open_photo(make_photo(exif=exif))
        self.assertEqual(len(Image.open(make_copy(photo)).getexif()), 0)


class DemoData:
    """Two users, three plants and one leaf photo for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        shrub = PlantType.objects.create(name="Shrub")
        more = {"plant_type": shrub, "care": "Needs sunlight."}
        self.hibiscus = Plant.objects.create(name="Hibiscus", local_name="Gudhal", **HIBISCUS, **more)
        self.mint = Plant.objects.create(name="Mint", **MINT, **more)
        self.private = Plant.objects.create(
            name="Secret plant", owner=self.ravi, **HIBISCUS, **more)
        self.leaf = LeafPhoto.objects.create(
            owner=self.asha, photo=make_photo(DARK), leaf_shape="oval",
            leaf_edge="toothed", leaf_size="medium", leaf_smell="no")
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "plant_list", "plant_create", "leaf_list",
                 "leaf_upload", "result_list", "dashboard"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["plant_create", "leaf_list", "result_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_private_plant_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("plant_list")), "Secret plant")
        response = self.client.get(reverse("plant_detail", args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_open_my_leaf(self):
        self.client.force_login(self.ravi)
        for name in ["leaf_detail", "leaf_update", "leaf_photo", "leaf_delete"]:
            response = self.client.get(reverse(name, args=[self.leaf.pk]))
            self.assertEqual(response.status_code, 404)

    def test_search_is_saved_and_a_plant_is_chosen(self):
        response = self.client.post(reverse("leaf_identify", args=[self.leaf.pk]), follow=True)
        self.assertContains(response, "Never eat a plant")
        self.assertContains(response, "Demo mode")
        self.assertNotContains(response, "Secret plant")
        result = Identification.objects.get()
        best = result.matches.first()
        self.assertEqual((best.plant, best.score), (self.hibiscus, 100))
        self.client.post(reverse("result_choose", args=[result.pk, best.pk]))
        result.refresh_from_db()
        self.assertEqual(result.chosen_plant, self.hibiscus)

    def test_fake_photo_is_refused(self):
        fake = SimpleUploadedFile("leaf.jpg", b"this is not a photo")
        response = self.client.post(reverse("leaf_upload"), {"photo": fake})
        self.assertIn("photo", response.context["form"].errors)
        self.assertEqual(LeafPhoto.objects.count(), 1)

    def test_search_uses_the_local_name(self):
        response = self.client.get(reverse("plant_list"), {"q": "gudhal"})
        self.assertContains(response, "Hibiscus")
        self.assertNotContains(response, "Mint")


@override_settings(GEMINI_API_KEY="test-key", STORAGES=TEST_STORAGES)
class AiTests(DemoData, TestCase):
    def setUp(self):
        super().setUp()
        self.matches = find_matches(HIBISCUS, [self.hibiscus, self.mint])

    @patch("plantid.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        answer = ('{"leaf_visible": true, "possible_plant": "Hibiscus", '
                  '"reason": "Small teeth", "similar_plant": "Mulberry"}')
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": answer}]}
        ]}
        text, source = ai.get_opinion(self.leaf, self.matches)
        self.assertEqual(source, "gemini")
        self.assertIn("Possible plant: Hibiscus", text)

    @patch("plantid.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("plantid.services.ai", "WARNING"):
            text, source = ai.get_opinion(self.leaf, self.matches)
        self.assertEqual(source, "demo")
        self.assertIn("Check the size.", text)
        self.assertNotIn("Check the shape.", text)


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class ApiTests(DemoData, TestCase):
    def test_api_finds_the_plant(self):
        response = self.client.post("/api/identifications/", {"leaf": self.leaf.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["matches"][0]["plant"], "Hibiscus (Gudhal)")

    def test_api_is_private(self):
        self.client.force_login(self.ravi)
        response = self.client.post("/api/identifications/", {"leaf": self.leaf.pk})
        self.assertEqual(response.status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/plants/").status_code, 403)
''')
    error_pages(o, P)

LESSON = lesson19(P, 16, "the points",
    [("plantid/tests.py", "def test_all_facts_equal_gives_100", 5, "Test the logic", ["Hibiscus and Mint are equal in shape and edge: 40 + 20 points.", "We know the right answer before the test runs."]),
     ("plantid/tests.py", "def test_other_user_cannot_open_my_leaf", 5, "Test the security", ["Ravi must not see Asha's photo.", "Four pages are checked in one loop."]),
     ("plantid/tests.py", "def test_no_internet_uses_demo", 6, "Test without internet", ["`side_effect` makes the request fail on purpose.", "The app must use demo mode and not crash."])],
    "Write 3 tests for the points.", "If you change the points by mistake, a test fails", "Add a test for the Change answers page.")
