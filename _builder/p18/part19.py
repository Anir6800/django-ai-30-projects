from common import L19, error_pages
from text import K


def code(o):
    o = K.ops(o)
    o.write("movies/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Movie, Pick, WatchItem
from .services import tmdb
from .services.picker import pick_movies, score_movie

COMEDY = {"title": "Umbrella", "genre": "comedy", "moods": "funny, relaxing",
          "language": "hi", "minutes": 104}
HORROR = {"title": "Cellar", "genre": "horror", "moods": "scary", "language": "en", "minutes": 94}
TMDB_ANSWER = {"results": [
    {"id": 7, "title": "Test Film", "genre_ids": [35, 18], "original_language": "hi",
     "release_date": "2020-05-01"},
    {"id": 8, "title": "", "genre_ids": []},
]}


class PickerTests(SimpleTestCase):
    def test_all_wishes_give_100(self):
        score, reasons = score_movie(Movie(**COMEDY), ["funny"], "comedy", "hi", 120)
        self.assertEqual((score, len(reasons)), (100, 4))

    def test_half_of_the_moods_gives_half_of_the_points(self):
        self.assertEqual(score_movie(Movie(**COMEDY), ["funny", "scary"])[0], 50)

    def test_long_film_gets_no_time_points(self):
        score, reasons = score_movie(Movie(**COMEDY), ["funny"], max_minutes=100)
        self.assertEqual((score, len(reasons)), (73, 1))  # 40 of 55 points

    def test_watched_films_are_left_out(self):
        movies = [Movie(pk=1, **COMEDY), Movie(pk=2, **HORROR)]
        self.assertEqual(pick_movies(movies, {"moods": ["funny"]}, {1}), [])

    def test_no_wishes_does_not_crash(self):
        self.assertEqual(pick_movies([Movie(pk=1, **COMEDY)], {}), [])


@override_settings(TMDB_TOKEN="test-token")
class TmdbTests(SimpleTestCase):
    wishes = {"moods": ["funny"], "genre": "", "language": "hi", "max_minutes": 120}

    @override_settings(TMDB_TOKEN="")
    def test_no_token_uses_samples(self):
        self.assertEqual(tmdb.get_movies(["sample"], self.wishes), (["sample"], "demo"))

    @patch("movies.services.tmdb.requests.get")
    def test_real_films_are_read_and_scored(self, get):
        get.return_value.json.return_value = TMDB_ANSWER
        movies, source = tmdb.get_movies([], self.wishes)
        best = pick_movies(movies, self.wishes)[0]
        self.assertEqual((source, best["title"], best["score"]), ("tmdb", "Test Film", 100))
        self.assertEqual(get.call_args.kwargs["params"]["with_genres"], "35")

    @patch("movies.services.tmdb.requests.get", side_effect=requests.ConnectionError)
    def test_no_internet_uses_samples(self, get):
        with self.assertLogs("movies.services.tmdb", "WARNING"):
            self.assertEqual(tmdb.get_movies(["sample"], self.wishes)[1], "demo")


class DemoData:
    """Two users, two sample films and one private film."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.comedy = Movie.objects.create(**COMEDY)
        self.horror = Movie.objects.create(**HORROR)
        self.private = Movie.objects.create(**{**COMEDY, "title": "Home Video"}, owner=self.ravi)
        self.client.force_login(self.asha)


@override_settings(TMDB_TOKEN="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "movie_list", "movie_create", "watchlist", "pick",
                 "dashboard", "pick_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["movie_create", "watchlist", "pick", "dashboard", "pick_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_film_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("movie_list")), "Home Video")
        for name in ["movie_detail", "movie_update", "movie_delete", "watch_save"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_rating_rules(self):
        page = reverse("watch_save", args=[self.comedy.pk])
        response = self.client.post(page, {"status": "want", "rating": 5})
        self.assertContains(response, "only after you watch it")
        for rating in (5, 4):  # the second time changes the old row
            self.client.post(page, {"status": "watched", "rating": rating})
        self.assertEqual(WatchItem.objects.get().rating, 4)

    def test_result_is_saved_and_private(self):
        response = self.client.post(reverse("pick"), {"moods": ["funny"]}, follow=True)
        self.assertContains(response, "Umbrella")
        self.assertContains(response, "Demo mode")
        self.assertNotContains(response, "Home Video")
        self.client.force_login(self.ravi)
        page = reverse("pick_detail", args=[Pick.objects.get().pk])
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_pick_needs_one_wish(self):
        response = self.client.post(reverse("pick"), {"genre": ""})
        self.assertContains(response, "Choose a mood, genre, language or time first.")
        self.assertEqual(Pick.objects.count(), 0)


@override_settings(TMDB_TOKEN="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_result(self):
        response = self.client.post("/api/picks/", {"moods": ["scary"], "language": "en"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual([i["title"] for i in response.json()["items"]], ["Cellar"])

    def test_api_watchlist_rules(self):
        data = {"movie": self.comedy.pk, "status": "watched", "rating": 5}
        self.assertEqual(self.client.post("/api/watchlist/", data).status_code, 201)
        self.assertEqual(self.client.post("/api/watchlist/", data).status_code, 400)
        data["movie"] = self.private.pk
        self.assertEqual(self.client.post("/api/watchlist/", data).status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/movies/").status_code, 403)
''')
    error_pages(o)


LESSON = K.lesson(L19,
    analogy="Before the first show, the cinema staff play one minute of the film. Is the sound fine? Is the picture clear? Tests are that one minute, before the guests arrive.",
    concepts=[("Unit test", "Checks one small function, such as the film score."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real TMDB service.")],
    code=[("movies/tests.py", "def test_half_of_the_moods", 2, "Test the logic", ["One of two moods must give 50%.", "No database is needed for this test."]),
          ("movies/tests.py", "def test_other_users_film", 5, "Test the security", ["Asha must not see Ravi's private film.", "The list and four pages are checked."]),
          ("movies/tests.py", "def test_result_is_saved", 8, "Test the full flow", ["Find a funny film and check the saved page.", "Then another user tries to open the result."])],
    build=["Write picker tests first, because they are the easiest.", "Add tests for sample films and a fake TMDB answer.", "Test pages, rating rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    expected=["The terminal shows `Ran 17 tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
    task=["Write 3 tests for the picker.", "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you change the points, a test fails"],
    extra="Add a test for removing a film from the watchlist.",
    quiz=[("Which command runs the tests?", "python manage.py test"),
          ("Do tests change your real database?", "No, Django creates a temporary one."),
          ("Why do we mock TMDB?", "Tests must be fast, free and work without internet.")])
