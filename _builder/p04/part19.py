import kit
from text import K


def code(o):
    o = K.ops(o)
    o.write("lectures/tests.py", '''
import io
import json
import tempfile
import wave
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Lecture, NoteSet, Subject
from .services import ai
from .services.notes import make_notes
from .services.study import check_quiz

TEXT = (
    "Water moves between the land, the sea and the air. The sun heats water in rivers and lakes. "
    "Some water changes into vapour, and this is called evaporation. Cold air changes vapour into "
    "small drops, and this is called condensation. Many drops together make clouds in the sky. "
    "Heavy drops fall from clouds as rain. Rain water flows into rivers and returns to the sea. "
    "Plants and animals need fresh water from rain and rivers."
)
GOOD_NOTES = {
    "summary": ["Water moves."],
    "sections": [{"heading": "Rain", "points": ["Rain falls."]}],
    "questions": [{"text": "Rain is _____", "options": ["water", "sand", "gas", "milk"], "answer": "water"}],
}


def wav_file():
    """A real WAV file with a tenth of a second of silence."""
    data = io.BytesIO()
    with wave.open(data, "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(1)
        sound.setframerate(8000)
        sound.writeframes(bytes([128]) * 800)
    return SimpleUploadedFile("lecture.wav", data.getvalue())


def gemini_reply(text):
    return {"steps": [{"type": "model_output", "content": [{"type": "text", "text": text}]}]}


class NotesTests(SimpleTestCase):
    def test_summary_uses_real_sentences(self):
        summary = make_notes(TEXT)["summary"]
        self.assertEqual(len(summary), 4)
        for sentence in summary:
            self.assertIn(sentence, TEXT)

    def test_quiz_answer_is_hidden(self):
        questions = make_notes(TEXT)["questions"]
        self.assertGreaterEqual(len(questions), 3)
        for question in questions:
            self.assertIn(question["answer"], question["options"])
            self.assertEqual(len(set(question["options"])), 4)
            self.assertNotRegex(question["text"].lower(), rf"\\b{question['answer']}\\b")

    def test_very_short_text_does_not_crash(self):
        self.assertEqual(make_notes("Hello.")["questions"], [])


@override_settings(GEMINI_API_KEY="")
class AiTests(SimpleTestCase):
    def test_demo_mode_without_key(self):
        self.assertEqual(ai.get_notes(TEXT), (make_notes(TEXT), "demo"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("lectures.services.ai.requests.post")
    def test_gemini_notes_are_read(self, post):
        post.return_value.json.return_value = gemini_reply(json.dumps(GOOD_NOTES))
        self.assertEqual(ai.get_notes(TEXT), (GOOD_NOTES, "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("lectures.services.ai.requests.post")
    def test_wrong_ai_answer_uses_demo(self, post):
        for bad in ["not json", "[]", '{"summary": ["Only this"]}']:
            post.return_value.json.return_value = gemini_reply(bad)
            with self.subTest(answer=bad), self.assertLogs("lectures.services.ai", "WARNING"):
                self.assertEqual(ai.get_notes(TEXT)[1], "demo")

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("lectures.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("lectures.services.ai", "WARNING"):
            self.assertEqual(ai.get_notes(TEXT)[1], "demo")


class DemoData:
    """Two users, one sample lecture and one private lecture."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        settings = override_settings(MEDIA_ROOT=folder.name)
        settings.enable()
        self.addCleanup(settings.disable)
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        self.subject = Subject.objects.create(name="Geography")
        self.sample = Lecture.objects.create(subject=self.subject, title="Water cycle", transcript=TEXT)
        self.private = Lecture.objects.create(
            subject=self.subject, title="Secret talk", transcript=TEXT, owner=self.ravi)
        self.client.force_login(self.asha)

    def upload(self, file):
        data = {"title": "My audio", "subject": self.subject.pk, "audio": file}
        return self.client.post(reverse("lecture_upload"), data, follow=True)


@override_settings(GEMINI_API_KEY="")
class PageTests(DemoData, TestCase):
    def test_every_page_opens(self):
        names = ["home", "about", "lecture_list", "lecture_create", "lecture_upload", "dashboard", "notes_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["lecture_create", "lecture_upload", "dashboard", "notes_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_lecture_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("lecture_list")), "Secret talk")
        for name in ["lecture_detail", "lecture_update", "lecture_delete", "lecture_audio"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_audio_is_private(self):
        self.assertContains(self.upload(wav_file()), "No transcript yet")
        url = reverse("lecture_audio", args=[Lecture.objects.get(title="My audio").pk])
        response = self.client.get(url)
        self.assertEqual(b"".join(response.streaming_content)[:4], b"RIFF")
        response.close()
        self.client.force_login(self.ravi)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_fake_audio_is_refused(self):
        response = self.upload(SimpleUploadedFile("song.mp3", b"this is only text"))
        self.assertContains(response, "Please upload a real MP3 or WAV file.")
        self.assertEqual(Lecture.objects.count(), 2)

    def test_sample_transcript_is_labelled(self):
        self.upload(wav_file())
        lecture = Lecture.objects.get(title="My audio")
        response = self.client.post(reverse("lecture_transcribe", args=[lecture.pk]), follow=True)
        self.assertContains(response, "not the words of your audio")

    def test_notes_and_quiz_are_saved(self):
        self.client.post(reverse("lecture_notes", args=[self.sample.pk]))
        notes = NoteSet.objects.get(owner=self.asha)
        answers = {f"q{i}": q["answer"] for i, q in enumerate(notes.questions)}
        answers["q0"] = "wrong word"
        self.client.post(reverse("notes_detail", args=[notes.pk]), answers)
        total = len(notes.questions)
        self.assertEqual(notes.results.get().score, round(100 * (total - 1) / total))

    def test_search(self):
        response = self.client.get(reverse("lecture_list"), {"q": "evaporation"})
        self.assertContains(response, "Water cycle")
        self.assertContains(self.client.get(reverse("lecture_list"), {"q": "cricket"}), "No lectures found.")


@override_settings(GEMINI_API_KEY="")
class ApiTests(DemoData, TestCase):
    def test_api_creates_notes(self):
        response = self.client.post("/api/notes/", {"lecture": self.sample.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["source"], "demo")

    def test_api_refuses_other_users_lecture(self):
        response = self.client.post("/api/notes/", {"lecture": self.private.pk})
        self.assertEqual(response.status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/lectures/").status_code, 403)
'''.replace("from .services.study import check_quiz\n", ""))
    kit.error_pages(o)


LESSON = K.lesson(kit.L19,
    code=[("lectures/tests.py", "def test_quiz_answer_is_hidden", 7, "Test the logic", ["Every question must have four different choices.", "The answer must be a choice, but must not be visible in the question."]),
          ("lectures/tests.py", "def test_audio_is_private", 8, "Test the security", ["Asha uploads a real, very short WAV file.", "Ravi knows the address but still gets a 404."]),
          ("lectures/tests.py", "def test_notes_and_quiz_are_saved", 8, "Test the full flow", ["The test makes notes and answers the quiz.", "One answer is wrong on purpose, so the score is not 100."])],
    task=["Write 3 tests for the notes logic.", "Test that guests are sent to the login page.", "Test that users cannot open each other's audio.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the notes logic, a test fails"],
    extra="Add a test for deleting a lecture and its audio file.")
