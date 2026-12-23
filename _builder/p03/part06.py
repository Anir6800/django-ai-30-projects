def code(o):
    o.write("interview/admin.py", '''
from django.contrib import admin

from .models import Question, Role


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["text", "role", "level", "created_at"]
    list_filter = ["role", "level"]
    search_fields = ["text", "key_points"]
''')
    o.write("interview/management/__init__.py", "")
    o.write("interview/management/commands/__init__.py", "")
    o.write("interview/management/commands/seed_demo.py", '''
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
                    text=text, defaults={
                        "role": role, "level": level, "key_points": key_points}
                )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Role.objects.count()} roles, {Question.objects.count()} questions"
        ))
''')

LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("interview/admin.py", "@admin.register(Question)", 5, "Show questions in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`search_fields` adds a search box."]),
          ("interview/management/commands/seed_demo.py", "def handle", 8, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "Each role has 8 questions in three levels."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `interview/admin.py`.", "Create the folders `interview/management/commands/`. Put an empty `__init__.py` in `management` and in `commands`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 4 roles, 32 questions`", "Roles and Questions are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Role and Question in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds roles and questions.", "Add one more question from the admin panel."],
    done=["You can filter questions by role in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add a new role from your own field with 5 questions.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
