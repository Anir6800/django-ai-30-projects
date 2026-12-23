def code(o):
    o.write("analyzer/tests.py", '''
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Analysis, JobDescription, Resume, Skill
from .services import ai
from .services.matcher import compare

RESUME = "Asha Sample. Skills: Python, HTML5, js and Git."
JOB = "We need Python, JavaScript, Django and Docker for our web team in Pune."
RESULT = {"matched": ["Python"], "missing": ["Django"]}


class MatcherTests(SimpleTestCase):
    def test_java_is_not_javascript(self):
        skills = [Skill(name="Java"), Skill(name="JavaScript", aliases="js")]
        result = compare("I know js", "JavaScript", skills)
        self.assertEqual(result["matched"], ["JavaScript"])
        self.assertEqual(compare("JavaScript", "Java", skills)["missing"], ["Java"])

    def test_special_characters(self):
        skills = [Skill(name="C++"), Skill(name="C#")]
        result = compare("C++, C#.", "C++ and C#", skills)
        self.assertEqual(result["score"], 100)

    def test_job_without_known_skills(self):
        self.assertEqual(compare("Python", "Nice person", [Skill(name="Python")])["score"], 0)


PLAN = "Week 1: Models\\nWeek 2: Views\\nWeek 3: Forms\\nWeek 4: Login"


@override_settings(GEMINI_API_KEY="")
class AdviceTests(SimpleTestCase):
    def test_demo_mode_without_key(self):
        text, source = ai.get_advice("Developer", RESULT)
        self.assertEqual(source, "demo")
        self.assertIn("Django", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("analyzer.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {"steps": [
            {"type": "model_output", "content": [{"type": "text", "text": PLAN}]}
        ]}
        self.assertEqual(ai.get_advice("Developer", RESULT), (PLAN, "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("analyzer.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("analyzer.services.ai", "WARNING"):
            self.assertEqual(ai.get_advice("Developer", RESULT)[1], "demo")


@override_settings(GEMINI_API_KEY="")
class PageTests(TestCase):
    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        for name, aliases in [("Python", ""), ("JavaScript", "js"), ("Django", ""), ("Docker", "")]:
            Skill.objects.create(name=name, aliases=aliases)
        self.sample = JobDescription.objects.create(title="Web Developer", description=JOB)
        self.private = JobDescription.objects.create(
            title="Secret Job", description=JOB, owner=self.ravi)
        self.resume = Resume.objects.create(owner=self.asha, title="My resume", text=RESUME)
        self.client.force_login(self.asha)

    def test_every_page_opens(self):
        names = ["home", "about", "job_list", "job_create", "resume_list", "resume_upload",
                 "dashboard", "analyze", "analysis_list"]
        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_guest_must_login(self):
        self.client.logout()
        for name in ["job_create", "resume_list", "dashboard", "analyze", "analysis_list"]:
            with self.subTest(page=name):
                self.assertIn("/accounts/login/", self.client.get(reverse(name)).url)

    def test_other_users_job_is_hidden(self):
        self.assertNotContains(self.client.get(reverse("job_list")), "Secret Job")
        for name in ["job_detail", "job_update", "job_delete"]:
            response = self.client.get(reverse(name, args=[self.private.pk]))
            self.assertEqual(response.status_code, 404)

    def test_analyze_saves_result(self):
        data = {"resume": self.resume.pk, "job": self.sample.pk}
        response = self.client.post(reverse("analyze"), data, follow=True)
        self.assertContains(response, "50%")
        self.assertEqual(Analysis.objects.get().missing, ["Django", "Docker"])

    def test_wrong_file_type_is_refused(self):
        photo = SimpleUploadedFile("photo.jpg", b"not a resume")
        response = self.client.post(reverse("resume_upload"), {"title": "Photo", "file": photo})
        self.assertContains(response, "Please upload a PDF or TXT file.")
        self.assertEqual(Resume.objects.count(), 1)

    def test_broken_pdf_is_refused(self):
        broken = SimpleUploadedFile("cv.pdf", b"this is not a real pdf")
        response = self.client.post(reverse("resume_upload"), {"title": "Broken", "file": broken})
        self.assertContains(response, "This PDF cannot be read")

    def test_search(self):
        response = self.client.get(reverse("job_list"), {"q": "docker"})
        self.assertContains(response, "Web Developer")
        response = self.client.get(reverse("job_list"), {"q": "cooking"})
        self.assertContains(response, "No jobs found.")


@override_settings(GEMINI_API_KEY="")
class ApiTests(PageTests):
    def test_api_creates_analysis(self):
        data = {"resume": self.resume.pk, "job": self.sample.pk}
        response = self.client.post("/api/analyses/", data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["score"], 50)

    def test_api_refuses_other_users_resume(self):
        self.client.force_login(self.ravi)
        data = {"resume": self.resume.pk, "job": self.sample.pk}
        self.assertEqual(self.client.post("/api/analyses/", data).status_code, 400)

    def test_api_needs_login(self):
        self.client.logout()
        self.assertEqual(self.client.get("/api/jobs/").status_code, 403)
'''.replace("class ApiTests(PageTests):", "class ApiTests(DemoData, TestCase):")
   .replace("class PageTests(TestCase):", "class PageTests(DemoData, TestCase):")
   .replace('''@override_settings(GEMINI_API_KEY="")
class PageTests''', '''class DemoData:
    """Two users, four skills, two jobs and one resume for the tests below."""

    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        for name, aliases in [("Python", ""), ("JavaScript", "js"), ("Django", ""), ("Docker", "")]:
            Skill.objects.create(name=name, aliases=aliases)
        self.sample = JobDescription.objects.create(title="Web Developer", description=JOB)
        self.private = JobDescription.objects.create(
            title="Secret Job", description=JOB, owner=self.ravi)
        self.resume = Resume.objects.create(owner=self.asha, title="My resume", text=RESUME)
        self.client.force_login(self.asha)


@override_settings(GEMINI_API_KEY="")
class PageTests''').replace('''class PageTests(DemoData, TestCase):
    def setUp(self):
        self.asha = User.objects.create_user("asha", password="demo-pass-123")
        self.ravi = User.objects.create_user("ravi", password="demo-pass-123")
        for name, aliases in [("Python", ""), ("JavaScript", "js"), ("Django", ""), ("Docker", "")]:
            Skill.objects.create(name=name, aliases=aliases)
        self.sample = JobDescription.objects.create(title="Web Developer", description=JOB)
        self.private = JobDescription.objects.create(
            title="Secret Job", description=JOB, owner=self.ravi)
        self.resume = Resume.objects.create(owner=self.asha, title="My resume", text=RESUME)
        self.client.force_login(self.asha)

''', '''class PageTests(DemoData, TestCase):
'''))
    o.write("analyzer/templates/404.html", '''
{% extends "analyzer/base.html" %}

{% block title %}Page not found{% endblock %}

{% block content %}
<div class="text-center py-5">
  <h1>Page not found</h1>
  <p>This page does not exist, or you do not have permission to see it.</p>
  <a class="btn btn-brand" href="{% url 'home' %}">Go to home page</a>
</div>
{% endblock %}
''')
    o.write("analyzer/templates/500.html", '''
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Something went wrong</title></head>
<body style="font-family: sans-serif; text-align: center; padding: 4rem">
  <h1>Something went wrong</h1>
  <p>Please try again after a few minutes.</p>
  <a href="/">Go to home page</a>
</body>
</html>
''')

LESSON = dict(
    title="Testing and error pages",
    goal="Write automatic tests for the main features and add friendly error pages.",
    outcomes=["Write tests for logic and pages", "Test security rules", "Create 404 and 500 pages"],
    analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
    concepts=[("Unit test", "Checks one small function, such as the matcher."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
    code=[("analyzer/tests.py", "def test_java_is_not_javascript", 5, "Test the logic", ["The name says what must be true.", "`assertEqual` compares the real and expected answers."]),
          ("analyzer/tests.py", "def test_other_users_job_is_hidden", 5, "Test the security", ["Asha must not see Ravi's private job.", "The list, detail, edit and delete pages are all checked."]),
          ("analyzer/tests.py", "def test_analyze_saves_result", 5, "Test the full flow", ["The test sends the form like a browser.", "Then it checks the page and the database."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py test"],
    build=["Write matcher tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    expected=["The terminal shows `Ran 16 tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
    mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
              ("Tests call the real AI", "Use `patch` or set the key to empty in the test."),
              ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")],
    task=["Write 3 tests for the matcher.", "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
    done=["python manage.py test ends with OK", "If you break the matcher, a test fails"],
    extra="Add a test for deleting a resume.",
    quiz=[("Which command runs the tests?", "python manage.py test"),
          ("Do tests change your real database?", "No, Django creates a temporary one."),
          ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")])
