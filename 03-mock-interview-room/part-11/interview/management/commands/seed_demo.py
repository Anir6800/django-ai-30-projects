"""Adds sample roles and questions. Safe to run many times."""
from django.core.management.base import BaseCommand

from interview.models import Question, Role

# Role: list of (level, question, key points). "/" means "or".
QUESTIONS = {
    "Python Developer": [
        ("easy", "What is the difference between a list and a tuple?",
         "can change/mutable, cannot change/immutable, brackets/parentheses"),
        ("easy", "What is a dictionary in Python and when do you use it?",
         "key, value, fast/quick, curly brackets/braces"),
        ("easy", "What is a function and why do we use functions?",
         "def, reuse/again, argument/parameter, return"),
        ("medium", "Explain exception handling in Python.",
         "try, except, finally, error/crash"),
        ("medium", "What is a Django model?",
         "class, table, field/column, migration/migrate"),
        ("medium", "What is a virtual environment and why is it useful?",
         "package/library, separate/isolated, version, project"),
        ("hard", "What is a decorator in Python?",
         "function, wrap/wraps/around, at sign/@, login_required/login required/logging"),
        ("hard", "What is the difference between GET and POST requests?",
         "read/fetch, save/send/submit, url/address, csrf/secure/body"),
    ],
    "Frontend Developer": [
        ("easy", "What are HTML, CSS and JavaScript used for?",
         "structure/content, style/design, behaviour/interactive/action"),
        ("easy", "What is responsive design?",
         "mobile/phone, screen size/screen, media query/bootstrap, layout"),
        ("easy", "What is the difference between a class and an id in HTML?",
         "unique/one element, many/multiple, css/selector"),
        ("medium", "Explain the CSS box model.",
         "content, padding, border, margin"),
        ("medium", "What is an event in JavaScript?",
         "click, user, listener/addeventlistener, function"),
        ("medium", "What is the difference between let and const?",
         "change/reassign, cannot change/constant/fixed, block/scope"),
        ("hard", "What is an API and how does a page use it?",
         "data, request/fetch, json, server"),
        ("hard", "How do you make a website faster?",
         "image/images, cache/caching, minify/smaller, request/requests"),
    ],
    "Data Analyst": [
        ("easy", "What is the difference between mean and median?",
         "average, middle, outlier/extreme"),
        ("easy", "What does a data analyst do?",
         "collect, clean, chart/report/dashboard, decision/decisions"),
        ("easy", "Which chart would you choose to show sales over time and why?",
         "line, trend/change, time/month, axis"),
        ("medium", "How do you handle missing values in data?",
         "remove/drop/delete, fill/replace, mean/median/average, reason/why"),
        ("medium", "What is a JOIN in SQL?",
         "table/tables, column/key, inner, left"),
        ("medium", "Explain GROUP BY in SQL with an example.",
         "group, count/sum/average, category/column, having"),
        ("hard", "What is the difference between correlation and causation?",
         "together/related, cause, example, other reason/third factor"),
        ("hard", "How do you check whether a report is correct?",
         "source, total/sum, sample/compare, duplicate/duplicates"),
    ],
    "HR Round": [
        ("easy", "Tell me about yourself.",
         "study/student/degree, skill/skills, project/projects, goal/interested"),
        ("easy", "Why do you want this internship?",
         "learn, skill/skills, company/team, contribute/help"),
        ("easy", "What are your strengths?",
         "example/project, team/teamwork, learn/learner, result/completed"),
        ("medium", "Tell me about a project you worked on.",
         "problem, my role/i built/i made, technology/python/tool, result/learned"),
        ("medium", "What is one weakness you are improving?",
         "weakness/difficult, improve/improving, practice/practise/course, example/now"),
        ("medium", "How do you manage study and project work together?",
         "plan/schedule, priority/important, time, deadline"),
        ("hard", "Tell me about a disagreement in a team and how you solved it.",
         "listen/listened, discuss/talked, solution/agreed, team"),
        ("hard", "Where do you see yourself in three years?",
         "learn, role/developer/analyst, project/projects, team/lead"),
    ],
}


class Command(BaseCommand):
    help = "Add sample roles and questions"

    def handle(self, *args, **options):
        for role_name, items in QUESTIONS.items():
            role, _ = Role.objects.get_or_create(name=role_name)
            for level, text, key_points in items:
                Question.objects.get_or_create(
                    text=text, owner=None, defaults={
                        "role": role, "level": level, "key_points": key_points}
                )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Role.objects.count()} roles, {Question.objects.count()} questions"
        ))
