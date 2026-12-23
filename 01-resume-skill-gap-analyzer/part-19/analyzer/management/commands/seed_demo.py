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
                title=title, company=company, owner=None, defaults={"description": text}
            )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Skill.objects.count()} skills, {JobDescription.objects.count()} jobs"
        ))
