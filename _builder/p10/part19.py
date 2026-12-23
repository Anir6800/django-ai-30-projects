from common import L19, error_pages
from text import K


def code(o):
    o = K.ops(o)
    o.write("books/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Book, Reading, Suggestion
from .services import ai
from .services.recommender import learn_taste, recommend

ITEM = {"title": "Dracula", "author": "Bram Stoker", "genre": "Horror", "score": 80,
        "reasons": ["Fits your mood today: dark"]}


def book(pk, title, genre, moods):
    return Book(pk=pk, title=title, genre=genre, moods=moods)


class RecommenderTests(SimpleTestCase):
    def setUp(self):
        self.liked = book(1, "Case One", "mystery", "exciting")
        self.mystery = book(2, "Case Two", "mystery", "exciting, dark")
        self.poems = book(3, "Quiet Poems", "ideas", "calm")

    def test_stars_become_points(self):
        bad = Reading(book=self.poems, rating=1)
        genres, moods = learn_taste([Reading(book=self.liked, rating=5), bad])
        self.assertEqual((genres["mystery"], genres["ideas"], moods["calm"]), (2, -2, -2))

    def test_liked_genre_is_suggested_with_reason(self):
        found = recommend([self.liked, self.mystery, self.poems], [Reading(book=self.liked, rating=5)])
        self.assertEqual([item["title"] for item in found], ["Case Two"])
        self.assertIn("You liked Case One, also mystery", found[0]["reasons"])

    def test_new_user_gets_books_for_the_mood(self):
        found = recommend([self.mystery, self.poems], [], ["calm"])
        self.assertEqual([(i["title"], i["score"]) for i in found], [("Quiet Poems", 100)])

    def test_no_ratings_and_no_mood_does_not_crash(self):
        self.assertEqual(recommend([self.mystery], []), [])


@override_settings(GEMINI_API_KEY="")
class NoteTests(SimpleTestCase):
    def test_demo_mode_without_key(self):
        text, source = ai.get_note([ITEM], [])
        self.assertEqual(source, "demo")
        self.assertIn("Fits your mood today: dark.", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("books.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Read it at night"}]}
        ]}
        self.assertEqual(ai.get_note([ITEM], []), ("Read it at night", "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("books.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("books.services.ai", "WARNING"):
            self.assertEqual(ai.get_note([ITEM], [])[1], "demo")


class DemoData:
    """Two users, two sample books and one private book."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.first = Book.objects.create(title="Case One", genre="mystery", moods="exciting")
        self.second = Book.objects.create(title="Case Two", genre="mystery", moods="dark")
        self.private = Book.objects.create(
            title="Secret Diary", genre="mystery", moods="dark", owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "book_list", "book_create", "reading_list", "suggest",
                 "dashboard", "suggestion_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["book_create", "reading_list", "suggest", "dashboard", "suggestion_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_book_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("book_list")), "Secret Diary")
        for name in ["book_detail", "book_update", "book_delete", "reading_save"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_rating_rules(self):
        page = reverse("reading_save", args=[self.first.pk])
        response = self.client.post(page, {"status": "want", "rating": 5})
        self.assertContains(response, "only after you finish it")
        self.assertEqual(self.client.post(page, {"status": "finished", "rating": 9}).status_code, 200)
        self.assertEqual(Reading.objects.count(), 0)
        for rating in (5, 4):  # the second time changes the old row
            self.client.post(page, {"status": "finished", "rating": rating})
        self.assertEqual(Reading.objects.get().rating, 4)

    def test_suggestion_is_saved_and_private(self):
        Reading.objects.create(owner=self.asha, book=self.first, status="finished", rating=5)
        response = self.client.post(reverse("suggest"), {"genre": ""}, follow=True)
        self.assertContains(response, "Case Two")
        self.assertNotContains(response, "Secret Diary")
        self.client.force_login(self.ravi)
        page = reverse("suggestion_detail", args=[Suggestion.objects.get().pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_suggest_needs_mood_or_rating(self):
        self.assertContains(self.client.post(reverse("suggest"), {"genre": ""}), "Choose a mood")

    def test_search_and_filter(self):
        self.assertContains(self.client.get(reverse("book_list"), {"mood": "dark"}), "Case Two")
        self.assertContains(self.client.get(reverse("book_list"), {"q": "cooking"}), "No books found.")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_suggestion(self):
        response = self.client.post("/api/suggestions/", {"moods": ["dark"]})
        self.assertEqual(response.status_code, 201)
        self.assertEqual([i["title"] for i in response.json()["items"]], ["Case Two"])

    def test_api_reading_rules(self):
        data = {"book": self.first.pk, "status": "finished", "rating": 5}
        self.assertEqual(self.client.post("/api/reading/", data).status_code, 201)
        self.assertEqual(self.client.post("/api/reading/", data).status_code, 400)
        data["book"] = self.private.pk
        self.assertEqual(self.client.post("/api/reading/", data).status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/books/").status_code, 403)
''')
    error_pages(o)


LESSON = K.lesson(L19,
    analogy="Before a book is printed, someone reads it to find mistakes. One mistake found early is cheap. The same mistake in a thousand copies is not. Tests read our code before the users do.",
    concepts=[("Unit test", "Checks one small function, such as the recommender."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
    code=[("books/tests.py", "def test_stars_become_points", 4, "Test the logic", ["5 stars must give +2 and 1 star must give -2.", "No database is needed for this test."]),
          ("books/tests.py", "def test_other_users_book", 5, "Test the security", ["Asha must not see Ravi's private book.", "The list and four pages are checked."]),
          ("books/tests.py", "def test_suggestion_is_saved", 9, "Test the full flow", ["A 5-star mystery must bring another mystery.", "Then another user tries to open the result."])],
    build=["Write recommender tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, rating rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    expected=["The terminal shows `Ran 17 tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
    task=["Write 3 tests for the recommender.", "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you change the points, a test fails"],
    extra="Add a test for removing a book from the reading list.",
    quiz=[("Which command runs the tests?", "python manage.py test"),
          ("Do tests change your real database?", "No, Django creates a temporary one."),
          ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")])
