T = "analyzer/templates/analyzer/"

def code(o):
    V, F = "analyzer/views.py", "analyzer/forms.py"
    o.write("analyzer/services/matcher.py", '''
"""Finds skills in text and compares a resume with a job. No AI needed."""
import re


def has_skill(skill, text):
    names = [skill.name] + skill.aliases.split(",")
    for name in names:
        name = name.strip().lower()
        if not name:
            continue
        # The letter before and after must not be part of a longer word,
        # so "Java" is not found inside "JavaScript".
        pattern = r"(?<![a-z0-9+#])" + re.escape(name) + r"(?![a-z0-9+#])"
        if re.search(pattern, text.lower()):
            return True
    return False


def find_skills(text, skills):
    return {skill.name for skill in skills if has_skill(skill, text)}


def compare(resume_text, job_text, skills):
    skills = list(skills)
    have = find_skills(resume_text, skills)
    need = find_skills(job_text, skills)
    matched = need & have
    score = round(100 * len(matched) / len(need)) if need else 0
    return {
        "score": score,
        "matched": sorted(matched),
        "missing": sorted(need - have),
        "extra": sorted(have - need),
    }
''')
    o.append(F, '''

class AnalyzeForm(BootstrapMixin, forms.Form):
    resume = forms.ModelChoiceField(queryset=Resume.objects.none())
    job = forms.ModelChoiceField(queryset=JobDescription.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["resume"].queryset = user.resumes.all()
        self.fields["job"].queryset = JobDescription.objects.visible_to(user)
''')
    o.replace(V, "import JobForm, ResumeForm, SignUpForm\nfrom .models import JobDescription, Resume\n", "import AnalyzeForm, JobForm, ResumeForm, SignUpForm\nfrom .models import JobDescription, Resume, Skill\nfrom .services.matcher import compare\n")
    o.append(V, '''

@login_required
def analyze(request):
    form = AnalyzeForm(request.POST or None, user=request.user)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        resume, job = form.cleaned_data["resume"], form.cleaned_data["job"]
        context["job"] = job
        context["result"] = compare(resume.text, job.description, Skill.objects.all())
    return render(request, "analyzer/analyze.html", context)
''')
    o.replace("analyzer/urls.py", '''name="resume_delete"),
''', '''name="resume_delete"),
    path("analyze/", views.analyze, name="analyze"),
''')
    o.write(T + "analyze.html", '''
{% extends "analyzer/base.html" %}

{% block title %}Analyze | Skill-Gap Analyzer{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Analyze</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "analyzer/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find my skill gap</button>
    </form>
    <p class="mt-3">No resume yet? <a href="{% url 'resume_upload' %}">Upload one</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      <h2 class="h4">Result for {{ job }}</h2>
      {% include "analyzer/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose a resume and a job. The result will appear here.</p>
    {% endif %}
  </div>
</div>
{% endblock %}
''')
    o.write(T + "_result.html", '''
<div class="card card-body mb-3">
  <div class="d-flex justify-content-between">
    <span class="fw-semibold">Match score</span>
    <span class="fs-4 fw-bold">{{ result.score }}%</span>
  </div>
  <div class="progress" role="progressbar" aria-label="Match score"
       aria-valuenow="{{ result.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ result.score }}%; background: var(--brand)"></div>
  </div>
</div>
{% if not result.matched and not result.missing %}
  <div class="alert alert-warning">
    No known skills were found in this job description. Add more skills in the admin panel.
  </div>
{% endif %}
<div class="card card-body">
  <h3 class="h6">Skills you have</h3>
  <p>{% for s in result.matched %}<span class="badge text-bg-success me-1">{{ s }}</span>{% empty %}None yet{% endfor %}</p>
  <h3 class="h6">Skills to learn</h3>
  <p>{% for s in result.missing %}<span class="badge text-bg-danger me-1">{{ s }}</span>{% empty %}Nothing is missing{% endfor %}</p>
  <h3 class="h6">Your other skills</h3>
  <p class="mb-0">{% for s in result.extra %}<span class="badge text-bg-secondary me-1">{{ s }}</span>{% empty %}None{% endfor %}</p>
</div>
''')
    o.replace(T + "base.html", '''">Resumes</a></li>
''', '''">Resumes</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'analyze' %}">Analyze</a></li>
''')

LESSON = dict(
    title="Main logic: find the skill gap",
    goal="Compare the resume with the job using plain Python and show a match score.",
    outcomes=["Search text for whole words with regex", "Compare two lists using Python sets", "Calculate a percentage score"],
    analogy="You have a shopping list (the job) and a kitchen shelf (your resume). Tick what you already have. Whatever is not ticked is what you must buy, or here, learn.",
    concepts=[("Regular expression", "A pattern for searching text."),
              ("Set", "A group with no duplicates. `need - have` gives the missing items."),
              ("Alias", "Another name for the same skill: js means JavaScript.")],
    code=[("analyzer/services/matcher.py", "def has_skill", 12, "Find one skill", ["Aliases are checked too.", "The pattern stops Java from matching JavaScript.", "`re.escape` makes C++ safe to search."]),
          ("analyzer/services/matcher.py", "def compare", 12, "Compare with sets", ["`&` means in both. `-` means only in the first.", "If the job has no known skill, the score is 0."]),
          ("analyzer/forms.py", "class AnalyzeForm", 8, "Offer only allowed choices", ["The lists depend on the logged-in user.", "Nobody can choose another user's resume."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/analyze/",
    build=["Write `services/matcher.py`.", "Create `AnalyzeForm`.", "Write the `analyze` view and URL.", "Create `analyze.html` and `_result.html`.", "Test with the sample resume and Python Django Developer."],
    expected=["The sample resume scores 60% for Python Django Developer", "A round meter shows the score", "The left list has your skills. The right list has Django, Docker, Linux and other missing skills"],
    mistakes=[("Java is found inside JavaScript", "Check the text before and after the word in the pattern."),
              ("`division by zero`", "Handle a job that has no known skills."),
              ("The score is always 0", "Run `seed_demo` so the Skill table is not empty.")],
    task=["Write a function that finds skills in a text.", "Compare resume skills with job skills using sets.", "Calculate the match score as a percentage.", "Show matched, missing and extra skills in clear lists."],
    done=["Java is not found in a text that only says JavaScript", "The sample resume gives a score and missing skills"],
    extra="Show a different progress bar colour for scores below 40, 40-70 and above 70.",
    quiz=[("What does need - have give?", "Skills the job needs but the resume does not have."),
          ("Why do we use re.escape?", "Because + in C++ has a special meaning in regex."),
          ("Job needs 10 skills and you have 7. What is the score?", "70%")])
