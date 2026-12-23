def code(o):
    o.write("analyzer/admin.py", '''
from django.contrib import admin

from .models import JobDescription, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "aliases"]
    list_filter = ["category"]
    search_fields = ["name", "aliases"]


@admin.register(JobDescription)
class JobDescriptionAdmin(admin.ModelAdmin):
    list_display = ["title", "company", "created_at"]
    search_fields = ["title", "company", "description"]
''')
    o.write("analyzer/management/__init__.py", "")
    o.write("analyzer/management/commands/__init__.py", "")
    o.write("analyzer/management/commands/seed_demo.py", '''
"""Adds sample skills and jobs. Safe to run many times."""
from django.core.management.base import BaseCommand

from analyzer.models import JobDescription, Skill

SKILLS = {
    "Programming": ["Python", "Java", "JavaScript:js, es6", "TypeScript", "C++", "C#", "PHP", "Kotlin"],
    "Web": ["HTML:html5", "CSS:css3", "Bootstrap", "React:react.js, reactjs", "Node.js:nodejs, node",
            "Django", "Flask", "REST API:rest apis, restful"],
    "Database": ["SQL", "MySQL", "PostgreSQL:postgres", "MongoDB", "SQLite"],
    "Data and AI": ["Machine Learning:ml", "Deep Learning", "Pandas", "NumPy", "scikit-learn:sklearn",
                    "TensorFlow", "Data Visualization", "Power BI", "Excel", "Statistics"],
    "Tools": ["Git", "GitHub", "Docker", "Linux", "AWS", "Postman", "CI/CD"],
    "Soft skills": ["Communication", "Teamwork:team work", "Problem Solving:problem-solving"],
}

JOBS = [
    ("Python Django Developer", "Bright Apps",
     "We need a fresher who knows Python, Django, HTML, CSS and SQL. You will build REST APIs, "
     "use Git every day and deploy with Docker on Linux. Good communication is important."),
    ("Data Analyst Intern", "Insight Labs",
     "Work with Excel, SQL, Python and Pandas. Make reports in Power BI. "
     "Knowledge of statistics and data visualization is needed. Teamwork matters."),
    ("Machine Learning Intern", "NextGen AI",
     "Strong Python and statistics. Experience with NumPy, Pandas, scikit-learn and TensorFlow. "
     "You should understand machine learning and deep learning basics and use GitHub."),
    ("Frontend Developer", "Pixel Works",
     "Build pages with HTML, CSS, JavaScript and React. TypeScript and Bootstrap are a plus. "
     "You will use Git, test APIs with Postman and show good problem solving."),
    ("Full Stack Developer", "CloudNest",
     "JavaScript, React, Node.js and MongoDB on the full stack. Docker, AWS and CI/CD knowledge "
     "is helpful. You will design REST APIs and work with a small team."),
]


class Command(BaseCommand):
    help = "Add sample skills and jobs"

    def handle(self, *args, **options):
        for category, items in SKILLS.items():
            for item in items:
                name, _, aliases = item.partition(":")
                Skill.objects.get_or_create(
                    name=name, defaults={"category": category, "aliases": aliases}
                )
        for title, company, text in JOBS:
            JobDescription.objects.get_or_create(
                title=title, company=company, defaults={"description": text}
            )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Skill.objects.count()} skills, {JobDescription.objects.count()} jobs"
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
    code=[("analyzer/admin.py", "@admin.register(Skill)", 5, "Show skills in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter on the right.", "`search_fields` adds a search box."]),
          ("analyzer/management/commands/seed_demo.py", "def handle", 7, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "Text after a colon becomes the alias."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `analyzer/admin.py`.", "Create the folders `analyzer/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 41 skills, 5 jobs`", "Skills and Job descriptions are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Skill and JobDescription in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds skills and jobs.", "Add one more job from the admin panel."],
    done=["You can search skills in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 5 more skills from your own field to the sample data.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
