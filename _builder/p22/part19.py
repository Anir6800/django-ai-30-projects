from common import TEST_HEAD, TEST_PHOTO, error_pages, lesson19
from text import P

def code(o):
    o.write("market/tests.py", TEST_HEAD + '''
from .models import Category, Offer, Product, ProductPhoto
from .services import ai, offers
from .services.fair_price import fair_price
from .services.photos import make_copy, open_photo
''' + TEST_PHOTO + '''

class FairPriceTests(SimpleTestCase):
    def item(self, price, original=1000, condition="good", age=2):
        return Product(price=price, original_price=original, condition=condition, age_years=age)

    def test_half_price_items_give_half_price(self):
        result = fair_price(self.item(2000, original=4000), [self.item(500)] * 3)
        self.assertEqual((result["low"], result["high"]), (1800, 2200))
        self.assertEqual((result["share"], result["verdict"]), (50, "fair"))

    def test_low_and_high_prices(self):
        others = [self.item(500)] * 3
        self.assertEqual(fair_price(self.item(300), others)["verdict"], "low")
        self.assertEqual(fair_price(self.item(900), others)["verdict"], "high")

    def test_similar_items_count_more(self):
        others = [self.item(500), self.item(500), self.item(100, condition="used", age=9)]
        # Weights are 4, 4 and 1, so the share is (2 + 2 + 0.1) / 9 = 46%.
        self.assertEqual(fair_price(self.item(500), others)["share"], 46)

    def test_too_few_items(self):
        self.assertIsNone(fair_price(self.item(500), [self.item(500)] * 2))

    def test_copy_has_no_hidden_data(self):
        exif = Image.Exif()
        exif[271] = "Phone maker"  # 271 is the tag for the maker of the camera
        photo = open_photo(make_photo(exif=exif))
        self.assertEqual(len(Image.open(make_copy(photo)).getexif()), 0)


class DemoData:
    """A seller, a buyer and one more user for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.meena = User.objects.create_user("meena", password="demo-pass-123")
        self.product = Product.objects.create(
            owner=self.asha, title="Study lamp", category=Category.objects.create(name="Home"),
            condition="good", age_years=1, original_price=1000, price=600,
            area="Dadar", contact="asha@example.com")
        self.client.force_login(self.ravi)


@override_settings(GEMINI_API_KEY="", STORAGES=TEST_STORAGES)
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "product_list", "product_create", "my_products",
                 "compare", "offer_list", "dashboard"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["product_create", "my_products", "offer_list", "dashboard"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_only_the_seller_can_change_a_product(self):
        for name in ["product_update", "product_delete", "product_photos"]:
            response = self.client.get(reverse(name, args=[self.product.pk]))
            self.assertEqual(response.status_code, 404)

    def test_fake_photo_and_fifth_photo_are_refused(self):
        self.client.force_login(self.asha)
        url = reverse("product_photos", args=[self.product.pk])
        fake = SimpleUploadedFile("lamp.jpg", b"this is not a photo")
        self.assertTrue(self.client.post(url, {"photo": fake}).context["form"].errors)
        for _ in range(5):
            response = self.client.post(url, {"photo": make_photo()})
        self.assertContains(response, "A product can have 4 photos.")
        self.assertEqual(ProductPhoto.objects.count(), 4)

    def test_search_and_highest_price(self):
        url = reverse("product_list")
        self.assertContains(self.client.get(url, {"q": "lamp"}), "Study lamp")
        self.assertNotContains(self.client.get(url, {"max_price": "500"}), "Study lamp")


class OfferTests(DemoData, TestCase):
    def setUp(self):
        super().setUp()
        self.offer = offers.make_offer(self.ravi, self.product, 400)
        self.url = reverse("offer_detail", args=[self.offer.pk])

    def test_counter_accept_and_practice_payment(self):
        self.assertNotContains(self.client.get(self.url), "asha@example.com")
        offers.counter(self.offer, self.asha, 500)
        offers.accept(self.offer, self.ravi)
        self.product.refresh_from_db()
        self.assertEqual((self.offer.amount, self.product.status), (500, "reserved"))
        self.assertContains(self.client.get(self.url), "asha@example.com")
        page = self.client.get(reverse("offer_pay", args=[self.offer.pk]))
        self.assertContains(page, "This is not a real payment.")
        self.client.post(reverse("offer_pay", args=[self.offer.pk]))
        self.product.refresh_from_db()
        self.assertEqual(self.product.status, "sold")

    def test_wrong_turn_and_wrong_amount(self):
        with self.assertRaises(offers.OfferError):
            offers.accept(self.offer, self.ravi)  # the buyer cannot accept his own offer
        with self.assertRaises(offers.OfferError):
            offers.counter(self.offer, self.asha, 5000)

    def test_third_user_cannot_open_the_offer(self):
        self.client.force_login(self.meena)
        self.assertEqual(self.client.get(self.url).status_code, 404)


@override_settings(GEMINI_API_KEY="test-key", STORAGES=TEST_STORAGES)
class AiTests(DemoData, TestCase):
    @patch("market.services.ai.requests.post")
    def test_gemini_text_is_used_and_contact_is_not_sent(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "A bright lamp."}]}
        ]}
        self.assertEqual(ai.write_description(self.product), ("A bright lamp.", "gemini"))
        self.assertNotIn("asha@example.com", str(post.call_args))

    @patch("market.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("market.services.ai", "WARNING"):
            text, source = ai.write_description(self.product)
        self.assertEqual(source, "demo")
        self.assertIn("Study lamp for sale.", text)


class ApiTests(DemoData, TestCase):
    def test_api_makes_an_offer(self):
        data = {"product": self.product.pk, "amount": 450}
        self.assertEqual(self.client.post("/api/offers/", data).status_code, 201)
        self.assertEqual(Offer.objects.get().buyer, self.ravi)
        self.assertEqual(self.client.post("/api/offers/", data).status_code, 400)  # only one

    def test_api_hides_the_contact(self):
        self.assertNotContains(self.client.get("/api/products/"), "asha@example.com")

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/products/").status_code, 403)
''')
    error_pages(o, P)

LESSON = lesson19(P, 18, "the fair price",
    [("market/tests.py", "def test_half_price_items_give_half_price", 4, "Test the logic", ["Three items cost half of their new price.", "So the fair price of a 4,000 rupee item is near 2,000."]),
     ("market/tests.py", "def test_wrong_turn_and_wrong_amount", 5, "Test the rules", ["The test expects an error.", "If the error does not come, the test fails."]),
     ("market/tests.py", "def test_third_user_cannot_open_the_offer", 3, "Test the privacy", ["Meena is not the buyer and not the seller.", "She must get a 404."])],
    "Write 3 tests for the fair price.", "If you change a weight by mistake, a test fails", "Add a test for the compare page with four products.")
