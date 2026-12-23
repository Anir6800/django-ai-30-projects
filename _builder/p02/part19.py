from common import TEST_HEAD, TEST_PHOTO, error_pages, lesson19
from text import P

def code(o):
    o.write("lostfound/tests.py", TEST_HEAD.replace("from io import BytesIO\n", "from datetime import timedelta\nfrom io import BytesIO\n").replace("from PIL", "from django.utils import timezone\nfrom PIL") + '''
from .models import Claim, Item, Place
from .services import ai
from .services.matcher import compare
from .services.photos import fingerprint, make_copy, open_photo
''' + TEST_PHOTO + '''

def make_item(place, **values):
    data = {"kind": "lost", "title": "Blue steel bottle", "category": "bottle", "colour": "blue",
            "date": timezone.localdate() - timedelta(days=2),
            "description": "Blue steel bottle with a yellow star", "place": place}
    return Item(**{**data, **values})


class MatcherTests(SimpleTestCase):
    def setUp(self):
        self.library = Place(name="Library", area="Academic block")
        self.gate = Place(name="Main gate", area="Outdoor area")

    def test_same_item_gets_a_high_score(self):
        lost = make_item(self.library)
        found = make_item(self.library, kind="found")
        self.assertEqual(compare(lost, found)["score"], 100)

    def test_different_item_gets_a_low_score(self):
        lost = make_item(self.library)
        found = make_item(self.gate, kind="found", title="Black bag", category="bag",
                          colour="black", description="Laptop charger inside")
        self.assertLess(compare(lost, found)["score"], 20)

    def test_found_before_lost_gets_no_date_points(self):
        lost = make_item(self.library)
        found = make_item(self.library, kind="found", date=lost.date - timedelta(days=5))
        reasons = {r["name"]: r["percent"] for r in compare(lost, found)["reasons"]}
        self.assertEqual(reasons["Date"], 0)


class PhotoTests(SimpleTestCase):
    def test_same_photo_has_same_fingerprint(self):
        photo = open_photo(make_photo())
        self.assertEqual(fingerprint(photo), fingerprint(photo.resize((400, 300))))

    def test_copy_has_no_hidden_data(self):
        exif = Image.Exif()
        exif[271] = "Phone maker"  # 271 is the tag for the maker of the camera
        photo = open_photo(make_photo(exif=exif))
        self.assertEqual(len(Image.open(make_copy(photo)).getexif()), 0)


class DemoData:
    """Two users, one lost item and one found item for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.place = Place.objects.create(name="Library", area="Academic block")
        self.lost = make_item(self.place, owner=self.asha)
        self.found = make_item(self.place, owner=self.ravi, kind="found", contact="90000 00002")
        self.lost.save()
        self.found.save()
        self.client.force_login(self.asha)

    def form_data(self, **values):
        return {"kind": "lost", "title": "My bag", "category": "bag", "colour": "black",
                "place": self.place.pk, "date": timezone.localdate(),
                "description": "Black bag with a long blue strap", **values}


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "item_list", "item_create", "claim_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["item_create", "claim_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_user_cannot_change_my_item(self):
        self.client.force_login(self.ravi)
        for name in ["item_update", "item_delete", "item_matches"]:
            response = self.client.get(reverse(name, args=[self.lost.pk]))
            self.assertEqual(response.status_code, 404)

    def test_contact_is_visible_only_after_accept(self):
        page = reverse("item_detail", args=[self.found.pk])
        self.assertNotContains(self.client.get(page), "90000 00002")
        self.client.post(reverse("claim_create", args=[self.found.pk]), {"message": "My name is on it"})
        claim = Claim.objects.get()
        self.assertEqual(claim.score, 100)
        answer = reverse("claim_answer", args=[claim.pk])
        self.assertEqual(self.client.post(answer, {"answer": "accept"}).status_code, 404)
        self.client.force_login(self.ravi)
        self.client.post(answer, {"answer": "accept"})
        self.client.force_login(self.asha)
        self.assertContains(self.client.get(page), "90000 00002")

    def test_photo_is_saved_and_needs_login(self):
        self.client.post(reverse("item_create"), self.form_data(photo=make_photo()))
        photo = reverse("item_photo", args=[Item.objects.get(title="My bag").pk])
        self.assertEqual(self.client.get(photo)["Content-Type"], "image/jpeg")
        self.client.logout()
        self.assertEqual(self.client.get(photo).status_code, 302)

    def test_fake_photo_and_future_date_are_refused(self):
        fake = SimpleUploadedFile("photo.jpg", b"this is not a photo")
        tomorrow = timezone.localdate() + timedelta(days=1)
        response = self.client.post(reverse("item_create"), self.form_data(photo=fake, date=tomorrow))
        self.assertContains(response, "The date cannot be in the future.")
        self.assertIn("photo", response.context["form"].errors)
        self.assertEqual(Item.objects.count(), 2)

    def test_search_and_filter(self):
        response = self.client.get(reverse("item_list"), {"q": "star", "kind": "found"})
        self.assertEqual(list(response.context["page"]), [self.found])
        response = self.client.get(reverse("item_list"), {"q": "camel"})
        self.assertContains(response, "No items found.")


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class AiTests(DemoData, TestCase):
    def setUp(self):
        super().setUp()
        self.lost.photo.save("photo.jpg", make_photo("red"))

    def test_demo_mode_reads_the_colour(self):
        details, source = ai.describe_photo(self.lost)
        self.assertEqual((details["colour"], source), ("red", "demo"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("lostfound.services.ai.requests.post")
    def test_gemini_answer_is_checked(self, post):
        answer = '{"category": "bottle", "colour": "red", "description": "A red bottle."}'
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": answer}]}
        ]}
        self.assertEqual(ai.describe_photo(self.lost)[1], "gemini")
        with self.assertRaises(ValueError):
            ai.check_details({"category": "spaceship", "colour": "red", "description": "x"})

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("lostfound.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("lostfound.services.ai", "WARNING"):
            self.assertEqual(ai.describe_photo(self.lost)[1], "demo")


class ApiTests(DemoData, TestCase):
    def test_api_hides_the_contact(self):
        response = self.client.get(f"/api/items/{self.found.pk}/")
        self.assertEqual(response.json()["title"], "Blue steel bottle")
        self.assertNotIn("contact", response.json())
        self.client.logout()
        self.assertEqual(self.client.get("/api/items/").status_code, 403)

    def test_api_matches_and_claims(self):
        matches = self.client.get(f"/api/items/{self.lost.pk}/matches/").json()
        self.assertEqual(matches[0]["item"]["id"], self.found.pk)
        data = {"item": self.found.pk, "message": "There is a scratch below"}
        self.assertEqual(self.client.post("/api/claims/", data).status_code, 201)
        self.assertEqual(self.client.post("/api/claims/", data).status_code, 400)
''')
    error_pages(o, P)

LESSON = lesson19(P, 17, "the matcher",
    [("lostfound/tests.py", "def test_same_item_gets_a_high_score", 4, "Test the logic", ["The name says what must be true.", "Two equal reports must score 100."]),
     ("lostfound/tests.py", "def test_other_user_cannot_change_my_item", 5, "Test the security", ["Ravi must not edit or delete Asha's item.", "Three pages are checked in one loop."]),
     ("lostfound/tests.py", "def test_photo_is_saved_and_needs_login", 6, "Test the upload", ["The test sends a real small photo that Pillow made.", "After logout, the same address sends the guest to login."])],
    "Write 3 tests for the matcher.", "If you break the matcher, a test fails", "Add a test for rejecting a claim.")
