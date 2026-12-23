from common import TEST_HEAD, TEST_PHOTO, error_pages, lesson19
from text import P

def code(o):
    o.write("plantcare/tests.py", TEST_HEAD + '''
from .models import Checkup, Crop, Disease, LeafPhoto
from .services import ai
from .services.leaf_colours import check_leaf
from .services.photos import make_copy, open_photo

GREEN, BROWN, YELLOW = (50, 130, 50), (115, 65, 30), (215, 195, 50)
''' + TEST_PHOTO + '''

def make_leaf(second_colour, percent):
    """A green picture with a stripe of another colour in the middle part."""
    photo = Image.new("RGB", (500, 500), GREEN)
    photo.paste(second_colour, (100, 100, 100 + 3 * percent, 400))
    return photo


class ColourTests(SimpleTestCase):
    def test_green_leaf_has_no_sign(self):
        self.assertEqual(check_leaf(make_leaf(GREEN, 0))["sign"], "none")

    def test_brown_and_yellow_are_found(self):
        brown, yellow = check_leaf(make_leaf(BROWN, 30)), check_leaf(make_leaf(YELLOW, 30))
        self.assertEqual((brown["sign"], brown["shares"]["brown"]), ("brown", 30))
        self.assertEqual((yellow["sign"], yellow["shares"]["yellow"]), ("yellow", 30))

    def test_confidence_is_never_high(self):
        self.assertEqual(check_leaf(make_leaf(BROWN, 10))["confidence"], "low")
        self.assertEqual(check_leaf(make_leaf(BROWN, 100))["confidence"], "medium")

    def test_grey_photo_is_unclear(self):
        self.assertEqual(check_leaf(Image.new("RGB", (300, 300), "grey"))["sign"], "unclear")

    def test_copy_has_no_hidden_data(self):
        exif = Image.Exif()
        exif[271] = "Phone maker"  # 271 is the tag for the maker of the camera
        photo = open_photo(make_photo(exif=exif))
        self.assertEqual(len(Image.open(make_copy(photo)).getexif()), 0)


class DemoData:
    """Two users, one crop, two diseases and one leaf photo for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.tomato = Crop.objects.create(name="Tomato", local_name="Tamatar")
        self.blight = Disease.objects.create(
            crop=self.tomato, name="Early blight", main_sign="brown",
            signs="Brown spots with rings", care="Remove the affected leaves.")
        self.private = Disease.objects.create(
            crop=self.tomato, name="Secret note", main_sign="brown",
            signs="Only for Ravi to read", care="Nothing", owner=self.ravi)
        self.leaf = LeafPhoto.objects.create(
            owner=self.asha, crop=self.tomato, photo=make_photo(BROWN))
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "disease_list", "disease_create", "leaf_list",
                 "leaf_upload", "checkup_list", "dashboard"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["disease_create", "leaf_list", "checkup_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_private_note_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("disease_list")), "Secret note")
        response = self.client.get(reverse("disease_detail", args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_open_my_leaf(self):
        self.client.force_login(self.ravi)
        for name in ["leaf_detail", "leaf_photo", "leaf_delete"]:
            response = self.client.get(reverse(name, args=[self.leaf.pk]))
            self.assertEqual(response.status_code, 404)

    def test_check_saves_a_possible_disease(self):
        response = self.client.post(reverse("leaf_check", args=[self.leaf.pk]), follow=True)
        self.assertContains(response, "Possible for Tomato, not certain")
        self.assertContains(response, "Demo mode")
        self.assertEqual(list(Checkup.objects.get().diseases.all()), [self.blight])

    def test_fake_photo_is_refused(self):
        fake = SimpleUploadedFile("leaf.jpg", b"this is not a photo")
        data = {"crop": self.tomato.pk, "photo": fake}
        response = self.client.post(reverse("leaf_upload"), data)
        self.assertIn("photo", response.context["form"].errors)
        self.assertEqual(LeafPhoto.objects.count(), 1)

    def test_search_uses_the_local_name(self):
        response = self.client.get(reverse("disease_list"), {"q": "tamatar"})
        self.assertContains(response, "Early blight")
        response = self.client.get(reverse("disease_list"), {"q": "banana"})
        self.assertContains(response, "No diseases found.")


@override_settings(GEMINI_API_KEY="test-key", STORAGES=TEST_STORAGES)
class AiTests(DemoData, TestCase):
    result = {"sign": "brown", "confidence": "low", "shares": {}}

    @patch("plantcare.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        answer = ('{"leaf_visible": true, "possible_problem": "Early blight", '
                  '"reason": "Brown rings", "first_steps": "Ask an expert"}')
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": answer}]}
        ]}
        text, source = ai.get_advice(self.leaf, self.result, [self.blight])
        self.assertEqual(source, "gemini")
        self.assertIn("Possible problem: Early blight", text)

    @patch("plantcare.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("plantcare.services.ai", "WARNING"):
            text, source = ai.get_advice(self.leaf, self.result, [self.blight])
        self.assertEqual(source, "demo")
        self.assertIn("Remove the affected leaves.", text)


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class ApiTests(DemoData, TestCase):
    def test_api_creates_a_checkup(self):
        response = self.client.post("/api/checkups/", {"leaf": self.leaf.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["sign"], "brown")

    def test_api_is_private(self):
        self.client.force_login(self.ravi)
        response = self.client.post("/api/checkups/", {"leaf": self.leaf.pk})
        self.assertEqual(response.status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get("/api/diseases/").status_code, 403)
''')
    error_pages(o, P)

LESSON = lesson19(P, 16, "the colour check",
    [("plantcare/tests.py", "def test_brown_and_yellow_are_found", 4, "Test the logic", ["We draw a green picture with a stripe of exactly 30%.", "So we know the right answer before the test runs."]),
     ("plantcare/tests.py", "def test_other_user_cannot_open_my_leaf", 5, "Test the security", ["Ravi must not see Asha's photo.", "The page, the photo and the delete page are all checked."]),
     ("plantcare/tests.py", "def test_check_saves_a_possible_disease", 5, "Test the full flow", ["The test presses the button like a browser.", "Then it checks the page and the database."])],
    "Write 3 tests for the colour check.", "If you change a colour limit by mistake, a test fails", "Add a test for a leaf with white powder.")
