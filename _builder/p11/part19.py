from common import TEST_HEAD, TEST_PHOTO, error_pages, lesson19
from text import P

def code(o):
    o.write("captions/tests.py", TEST_HEAD + '''
from .forms import tidy_hashtags
from .models import Post, Suggestion, Topic
from .services import ai
from .services.caption_maker import make_captions, make_hashtags
from .services.photo_facts import read_photo
from .services.photos import make_copy, open_photo
''' + TEST_PHOTO + '''

class PhotoFactTests(SimpleTestCase):
    def test_colour_light_and_shape(self):
        facts = read_photo(Image.new("RGB", (300, 200), (45, 110, 190)))
        self.assertEqual(facts, {"colours": ["blue"], "light": "soft", "shape": "wide"})

    def test_dark_and_bright(self):
        self.assertEqual(read_photo(Image.new("RGB", (90, 90), "black"))["light"], "dark")
        self.assertEqual(read_photo(Image.new("RGB", (90, 90), "white"))["light"], "bright")

    def test_copy_has_no_hidden_data(self):
        exif = Image.Exif()
        exif[271] = "Phone maker"  # 271 is the tag for the maker of the camera
        photo = open_photo(make_photo(exif=exif))
        self.assertEqual(len(Image.open(make_copy(photo)).getexif()), 0)


class CaptionTests(SimpleTestCase):
    facts = {"colours": ["blue", "sky blue"], "light": "bright", "shape": "tall"}

    def test_every_mood_gives_three_captions(self):
        for mood in ["happy", "calm", "funny", "proud"]:
            with self.subTest(mood=mood):
                captions = make_captions("Day at the beach", mood, self.facts)
                self.assertEqual(len(set(captions)), 3)
                self.assertNotIn("{", "".join(captions))

    def test_hashtags_have_no_repeats(self):
        topic = Topic(name="Travel", hashtags="#travel #happy")
        tags = make_hashtags(topic, "happy", self.facts)
        self.assertEqual(tags, ["#travel", "#happy", "#blue", "#skyblue", "#brightlight"])

    def test_user_hashtags_are_cleaned(self):
        self.assertEqual(tidy_hashtags("Travel, #trip travel"), ["#travel", "#trip"])


class DemoData:
    """Two users, one topic and one post of each user for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.topic = Topic.objects.create(name="Travel", hashtags="#travel #trip")
        self.post = Post.objects.create(
            owner=self.asha, title="Day at the beach", topic=self.topic, mood="calm", photo=make_photo())
        self.private = Post.objects.create(
            owner=self.ravi, title="Secret party", topic=self.topic, mood="happy", photo=make_photo())
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        for name in ["home", "about", "post_list", "post_create", "suggestion_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["post_create", "suggestion_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_post_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("post_list")), "Secret party")
        for name in ["post_detail", "post_photo", "post_update", "post_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_suggest_and_use_a_caption(self):
        page = self.client.post(reverse("post_suggest", args=[self.post.pk]), follow=True)
        self.assertContains(page, "Demo mode")
        suggestion = Suggestion.objects.get()
        self.client.post(reverse("suggestion_use", args=[suggestion.pk, 1]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.caption, suggestion.captions[1])
        response = self.client.post(reverse("suggestion_use", args=[suggestion.pk, 7]))
        self.assertEqual(response.status_code, 404)

    def test_fake_photo_is_refused(self):
        fake = SimpleUploadedFile("photo.jpg", b"this is not a photo")
        data = {"title": "Fake", "topic": self.topic.pk, "mood": "calm", "photo": fake}
        response = self.client.post(reverse("post_create"), data)
        self.assertIn("photo", response.context["form"].errors)
        self.assertEqual(Post.objects.count(), 2)

    def test_search(self):
        response = self.client.get(reverse("post_list"), {"q": "BEACH"})
        self.assertContains(response, "Day at the beach")
        response = self.client.get(reverse("post_list"), {"q": "camel"})
        self.assertContains(response, "No posts found.")


@override_settings(GEMINI_API_KEY="test-key", STORAGES=TEST_STORAGES)
class AiTests(DemoData, TestCase):
    facts = CaptionTests.facts

    @patch("captions.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        answer = '{"captions": ["One", "Two", "Three"], "hashtags": ["Beach day", "#sea"]}'
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": answer}]}
        ]}
        expected = (["One", "Two", "Three"], ["#beachday", "#sea"], "gemini")
        self.assertEqual(ai.suggest(self.post, self.facts), expected)

    @patch("captions.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("captions.services.ai", "WARNING"):
            self.assertEqual(ai.suggest(self.post, self.facts)[2], "demo")


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class ApiTests(DemoData, TestCase):
    def test_api_makes_suggestions_only_for_own_posts(self):
        response = self.client.post("/api/suggestions/", {"post": self.post.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(response.json()["captions"]), 3)
        response = self.client.post("/api/suggestions/", {"post": self.private.pk})
        self.assertEqual(response.status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/posts/").status_code, 403)
''')
    error_pages(o, P)

LESSON = lesson19(P, 16, "the caption maker",
    [("captions/tests.py", "def test_colour_light_and_shape", 3, "Test the logic", ["We make a plain blue picture, so we know the right answer.", "300 x 200 pixels is a wide photo."]),
     ("captions/tests.py", "def test_other_users_post_is_hidden", 5, "Test the security", ["Asha must not see Ravi's private post.", "The list, page, photo, edit and delete are all checked."]),
     ("captions/tests.py", "def test_suggest_and_use_a_caption", 9, "Test the full flow", ["The test presses the buttons like a browser.", "Caption number 7 does not exist, so the answer must be 404."])],
    "Write 3 tests for the photo facts and captions.", "If you remove a sentence by mistake, a test fails", "Add a test for deleting a post with a photo.")
