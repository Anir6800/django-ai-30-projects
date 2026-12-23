from pathlib import Path
from django.contrib.auth.models import User
from django.core.files import File
from analyzer.models import JobDescription, Resume
from analyzer.services.analysis import run_analysis

user = User.objects.create_user("demo", password="demo-pass-123")
path = Path("samples/sample_resume.pdf")
resume = Resume(owner=user, title="Sample fresher resume", text=Path("samples/sample_resume.txt").read_text())
with path.open("rb") as f:
    resume.file.save(path.name, File(f))
for title in ["Machine Learning Intern", "Data Analyst Intern", "Frontend Developer", "Python Django Developer"]:
    run_analysis(user, resume, JobDescription.objects.get(title=title))
