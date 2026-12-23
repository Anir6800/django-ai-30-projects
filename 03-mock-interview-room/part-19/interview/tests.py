from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Interview, Question, Role
from .services import ai
from .services.scorer import score_answer
from .services.session import start_interview

POINTS = "try, except, error/crash, finally"
CLEAR = "We put risky code in try and handle the error in except. " * 3
RESULT = {"score": 40, "answers": [
    {"question_text": "What is a loop?", "text": "It repeats", "score": 40,
     "missed": ["while"], "words": 2, "fillers": 1},
]}


class ScorerTests(SimpleTestCase):
    def test_marks_formula(self):
        result = score_answer(CLEAR, POINTS)  # 3 of 4 points, 36 words, no fillers
        self.assertEqual(result["missed"], ["finally"])
        self.assertEqual(result["score"], 82)  # 52.5 + 20 + 10

    def test_empty_answer_gets_zero(self):
        self.assertEqual(score_answer("", POINTS)["score"], 0)

    def test_filler_is_not_found_inside_words(self):
        self.assertEqual(score_answer("The number and the album", POINTS)["fillers"], 0)
        self.assertEqual(score_answer("Um, you know, a number", POINTS)["fillers"], 2)

    def test_another_name_is_accepted(self):
        self.assertEqual(score_answer("It stops a crash", POINTS)["found"], ["error"])


@override_settings(GEMINI_API_KEY="")
class FeedbackTests(SimpleTestCase):
    def test_demo_mode_without_key(self):
        text, source = ai.get_feedback("Developer", RESULT)
        self.assertEqual(source, "demo")
        self.assertIn("while", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("interview.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": "Good start"}]}
        ]}
        self.assertEqual(ai.get_feedback("Developer", RESULT), ("Good start", "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("interview.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("interview.services.ai", "WARNING"):
            self.assertEqual(ai.get_feedback("Developer", RESULT)[1], "demo")


class DemoData:
    """Two users, one role, six sample questions and one private question."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.role = Role.objects.create(name="Python Developer")
        for number in range(6):
            Question.objects.create(role=self.role, text=f"Sample {number}", key_points=POINTS)
        self.private = Question.objects.create(
            role=self.role, text="Secret question", key_points=POINTS, owner=self.ravi)
        self.client.force_login(self.asha)

    def finish(self, text=CLEAR):
        """Completes one interview through the pages, like a browser."""
        self.client.post(reverse("interview_start"), {"role": self.role.pk})
        interview = Interview.objects.first()
        for number in range(1, 6):
            url = reverse("interview_question", args=[interview.pk, number])
            response = self.client.post(url, {"text": text}, follow=True)
        interview.refresh_from_db()
        return interview, response


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "question_list", "question_create", "dashboard",
                 "interview_start", "interview_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["question_create", "dashboard", "interview_start", "interview_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_question_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("question_list")), "Secret question")
        for name in ["question_detail", "question_update", "question_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_other_users_interview_is_hidden(self):
        interview = start_interview(self.ravi, self.role, [self.private])
        response = self.client.get(reverse("interview_detail", args=[interview.pk]))
        self.assertEqual(response.status_code, 404)
        url = reverse("interview_question", args=[interview.pk, 1])
        self.assertEqual(self.client.post(url, {"text": "hello"}).status_code, 404)

    def test_full_interview_saves_result(self):
        interview, response = self.finish()
        self.assertEqual(interview.score, 82)
        self.assertContains(response, "Demo mode")
        self.assertEqual(interview.answers.first().missed, ["finally"])

    def test_finished_answers_are_locked(self):
        interview, _ = self.finish()
        self.client.post(reverse("interview_question", args=[interview.pk, 1]), {"text": "changed"})
        self.assertNotEqual(interview.answers.first().text, "changed")

    def test_search(self):
        response = self.client.get(reverse("question_list"), {"q": "sample 3", "role": self.role.pk})
        self.assertContains(response, "Sample 3")
        self.assertContains(self.client.get(reverse("question_list"), {"q": "cooking"}), "No questions found.")


class ApiTests(DemoData, TestCase):
    def test_api_marks_an_answer(self):
        question = Question.objects.get(text="Sample 1")
        response = self.client.post("/api/check-answer/", {"question": question.pk, "text": CLEAR})
        self.assertEqual(response.json()["score"], 82)

    def test_api_refuses_other_users_question(self):
        response = self.client.post("/api/check-answer/", {"question": self.private.pk, "text": CLEAR})
        self.assertEqual(response.status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/questions/").status_code, 403)
