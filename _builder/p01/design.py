"""The look of Project 1: a printed CV on a desk. build.py calls apply(n, o) after the code of part n."""
import aikit

T = "analyzer/templates/analyzer/"
CSS = "analyzer/static/analyzer/style.css"

STYLE = '''
/* The whole app looks like a printed CV: a dark side column and a white page. */
:root {
  --brand: #b45309;
  --brand-dark: #1e2a3a;
  --soft: #fdf6ec;
  --ink: #26303b;
  --line: #d9d2c5;
}

body {
  background: #cfc8bb;
  color: var(--ink);
  font-family: "Source Sans 3", sans-serif;
  font-size: 1.08rem;
}

h1, h2, .cv-title, .navbar-brand { font-family: "Libre Baskerville", serif; }
h1 { letter-spacing: -.02em; }
h2, h3 { color: var(--brand-dark); }
a { color: #92400e; }

/* The sheet of paper */
.sheet { max-width: 1180px; margin: 1.5rem auto; background: white; box-shadow: 0 10px 35px rgb(60 45 20 / 35%); }
main { min-height: 34rem; }

/* The side column with the name and the menu */
.navbar { background: var(--brand-dark); align-items: flex-start; }
.navbar-brand { white-space: normal; line-height: 1.3; }

.btn { border-radius: 0; }
.btn-brand { background: var(--brand); color: white; }
.btn-brand:hover { background: var(--brand-dark); color: white; }

/* CV headings have a line under them */
.cv-title { border-bottom: 2px solid var(--brand); padding-bottom: .35rem; font-size: 1.15rem; }

.card { border: 0; border-left: 3px solid var(--line); border-radius: 0; background: none; }
.form-control, .form-select { border-radius: 0; border-color: #a8a093; }

/* Steps are written like the work history of a CV */
.history { border-left: 2px solid var(--line); margin-left: .5rem; padding: 0; list-style: none; }
.history li { position: relative; padding: 0 0 1.1rem 1.6rem; }
.history li::before {
  content: ""; position: absolute; left: -8px; top: .4rem; width: 14px; height: 14px;
  border: 3px solid var(--brand); border-radius: 50%; background: white;
}

@media (min-width: 992px) {
  .sheet { display: grid; grid-template-columns: 250px 1fr; }
  .navbar { padding: 2.2rem 1rem; }
  .navbar > .container,
  .navbar .navbar-collapse { display: block !important; padding: 0; }
  .navbar .navbar-nav { flex-direction: column; margin: 1.5rem 0; }
  .site-footer { grid-column: 2; }
  .navbar-nav .nav-link { padding: .5rem .6rem; border-left: 3px solid transparent; }
  .navbar-nav .nav-link:hover { border-color: #f59e0b; background: #33425a; }
  main { padding: 2.5rem 3rem !important; }
}
'''

FONTS = '''  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/libre-baskerville@5/700.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-sans-3@5/400.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/source-sans-3@5/700.css">
'''

HOME = '''
{% extends "analyzer/base.html" %}

{% block content %}
<div class="row gy-4 gx-lg-5">
  <div class="col-md-7">
    <p class="text-uppercase fw-bold mb-2" style="color: var(--brand)">For students and freshers</p>
    <h1 class="display-6">Find the skills missing from your resume</h1>
    <p class="lead">Compare your resume with any job description and know what to learn next.</p>
    <a class="btn btn-brand btn-lg mb-4" href="{% url 'about' %}">How it works</a>

    <h2 class="cv-title mb-3">Three steps</h2>
    <ol class="history">
      {% for step in steps %}
      <li>
        <strong>{{ step.title }}</strong>
        <div>{{ step.text }}</div>
      </li>
      {% endfor %}
    </ol>
  </div>
  <div class="col-md-5">
    <h2 class="cv-title mb-3">Skills <small class="text-secondary">(example)</small></h2>
    {% for name, level in example %}
    <div class="skill-row">
      <span>{{ name }}</span>
      <span class="{% if level %}have{% else %}learn{% endif %}">{% if level %}on your resume{% else %}to learn{% endif %}</span>
    </div>
    {% endfor %}
    <div class="stamp mt-4">Skill match<strong>3 of 5</strong></div>
  </div>
</div>
{% endblock %}
'''
HOME_CSS = '''
/* One skill per line, like the skill list of a CV */
.skill-row { display: flex; justify-content: space-between; gap: 1rem; padding: .55rem 0; border-bottom: 1px dotted #a8a093; }
.have { color: #166534; font-weight: 700; }
.have::before { content: "\\2713  "; }
.learn { color: #b91c1c; }
.learn::before { content: "\\25CB  "; }

.stamp {
  width: fit-content; padding: .5rem 1.2rem; transform: rotate(-4deg); text-align: center;
  border: 3px double var(--brand); color: var(--brand); text-transform: uppercase; font-size: .8rem;
}
.stamp strong { display: block; font-size: 1.6rem; line-height: 1.2; }
'''

RESULT = '''
<div class="row g-4 align-items-center mb-3">
  <div class="col-auto">
    <div class="meter" style="--score: {{ result.score }}" role="img" aria-label="Match score {{ result.score }} percent">
      <span class="fs-4 fw-bold">{{ result.score }}%</span>
    </div>
  </div>
  <div class="col">
    <h2 class="h4 mb-1">Match score</h2>
    <p class="mb-0">Your resume shows {{ result.matched|length }} of the
      {{ result.matched|length|add:result.missing_count }} skills in this job.</p>
  </div>
</div>
{% if not result.matched and not result.missing %}
  <div class="alert alert-warning">
    No known skills were found in this job description. Add more skills in the admin panel.
  </div>
{% endif %}
<div class="row g-4">
  <div class="col-sm-6">
    <h3 class="cv-title">Skills you have</h3>
    {% for s in result.matched %}<div class="skill-row"><span>{{ s }}</span><span class="have">have</span></div>{% empty %}<p>None yet</p>{% endfor %}
  </div>
  <div class="col-sm-6">
    <h3 class="cv-title">Skills to learn</h3>
    {% for s in result.missing %}<div class="skill-row"><span>{{ s }}</span><span class="learn">learn</span></div>{% empty %}<p>Nothing is missing</p>{% endfor %}
  </div>
</div>
<p class="mt-3 mb-0"><strong>Your other skills:</strong> {{ result.extra|join:", "|default:"None" }}</p>
'''.replace("{{ result.matched|length|add:result.missing_count }}", "{% with have=result.matched|length need=result.missing|length %}{{ have|add:need }}{% endwith %}")
RESULT_CSS = '''
/* The round skill meter. --score comes from the template. */
.meter {
  width: 8rem; height: 8rem; border-radius: 50%; display: grid; place-items: center;
  background: radial-gradient(white 58%, transparent 59%), conic-gradient(var(--brand) calc(var(--score) * 1%), #e7e0d3 0);
}
'''
PLAN = '''
<section class="plan mt-4">
  <h3 class="cv-title d-flex justify-content-between">Learning plan
    ''' + aikit.label("result.advice_source") + '''
  </h3>
  <ol class="history mt-3 mb-0">
    {% for line in result.advice.splitlines %}{% if line.strip %}<li>{{ line }}</li>{% endif %}{% endfor %}
  </ol>
</section>
'''


def edit(o, path, *pairs):
    for old, new in pairs:
        o.replace(path, old, new)


def apply(n, o):
    if n == 4:
        o.write(CSS, STYLE + HOME_CSS)
        edit(o, T + "base.html",
             ('  <link rel="stylesheet" href="{% static \'analyzer/style.css\' %}">\n', FONTS + '  <link rel="stylesheet" href="{% static \'analyzer/style.css\' %}">\n'),
             ("<body>\n", "<body>\n  <div class=\"sheet\">\n"),
             ("  </main>\n", "  </main>\n  </div>\n"))
        o.write(T + "home.html", HOME)
    if n in (4, 7):  # part 7 writes views.py again
        o.replace("analyzer/views.py", '''    return render(request, "analyzer/home.html", {"steps": steps})''',
                  '''    # A made-up example for the picture on the home page.
    example = [("Python", True), ("SQL", True), ("Git", True), ("Docker", False), ("Linux", False)]
    return render(request, "analyzer/home.html", {"steps": steps, "example": example})''')
    if n == 13:
        o.write(T + "_result.html", RESULT)
        o.append(CSS, RESULT_CSS)
    if n == 14:
        aikit.wait(o, "analyzer")
        o.write(T + "_result.html", RESULT + PLAN.lstrip("\n"))
        o.replace(T + "analyze.html", '<form method="post" class="card card-body">', '<form method="post" class="card card-body" data-wait="Reading your resume and making a plan...">')
        edit(o, "analyzer/services/ai.py",
             ("def build_prompt", '''def check_plan(text):
    """The page shows one line per week, so we want the four weeks and nothing else."""
    weeks = [line.strip() for line in text.splitlines() if line.strip().startswith("Week ")]
    if len(weeks) != 4:
        raise ValueError("The plan does not have four weeks")
    return "\\n".join(weeks)


def build_prompt'''),
             ("return ask_gemini(build_prompt(job_title, result)), \"gemini\"", "return check_plan(ask_gemini(build_prompt(job_title, result))), \"gemini\""),
             ('''        "Write a 4-week learning plan in simple English, under 150 words. "
        "Use plain text without Markdown."''', '''        "Write a 4-week learning plan in simple English. Write exactly 4 lines. "
        "Start them with Week 1:, Week 2:, Week 3: and Week 4:. In each line "
        "name one skill, what to learn and one small thing to build. "
        "Use plain text without Markdown."'''))
    if n == 15:
        o.replace(T + "analyze.html", '<form method="post" class="card card-body">', '<form method="post" class="card card-body" data-wait="Reading your resume and making a plan...">') if "data-wait" not in (o.root / T / "analyze.html").read_text() else None
        o.append("analyzer/services/analysis.py", '''

def renew_advice(analysis):
    """Asks Gemini again and keeps the old plan when there is still no answer."""
    result = {"matched": analysis.matched, "missing": analysis.missing}
    advice, source = get_advice(analysis.job.title, result)
    if source == "gemini":
        analysis.advice, analysis.advice_source = advice, source
        analysis.save()
    return source == "gemini"
''')
        V = "analyzer/views.py"
        o.replace(V, "import run_analysis\n", "import renew_advice, run_analysis\n")
        o.replace(V, "@login_required\ndef analysis_delete", '''@login_required
@require_POST
def analysis_renew(request, pk):
    analysis = get_object_or_404(Analysis, pk=pk, owner=request.user)
    if renew_advice(analysis):
        messages.success(request, "Gemini wrote a new plan.")
    else:
        messages.info(request, "Gemini is not available. Add a key in .env or try again later.")
    return redirect("analysis_detail", pk=analysis.pk)


@login_required
def analysis_delete''')
        o.replace(V, "from django.shortcuts import get_object_or_404, redirect, render\n", "from django.shortcuts import get_object_or_404, redirect, render\nfrom django.views.decorators.http import require_POST\n")
        o.replace("analyzer/urls.py", '''    path("history/<int:pk>/delete/"''', '''    path("history/<int:pk>/renew/", views.analysis_renew, name="analysis_renew"),
    path("history/<int:pk>/delete/"''')
        o.replace(T + "analysis_detail.html", '{% include "analyzer/_result.html" %}\n', '''{% include "analyzer/_result.html" %}
<form method="post" action="{% url 'analysis_renew' result.pk %}" class="d-inline" data-wait="Asking Gemini again...">
  {% csrf_token %}
  <button class="btn btn-brand btn-sm mt-3" type="submit">Try again with Gemini</button>
</form>
''')
    if n == 17:
        o.replace("analyzer/static/analyzer/dashboard.js", 'const BRAND = "#0f766e";', 'const BRAND = "#b45309";')


LESSONS = {
    4: dict(
        outcomes=["Store CSS as a static file", "Load it in the base template", "Design a CV page with a side column"],
        goal="Add your own CSS file and make the app look like a printed CV.",
        code=[("analyzer/static/analyzer/style.css", ":root", 7, "Our colours", ["Colours are saved once in `:root`.", "Use them anywhere with `var(--brand)`."]),
              ("analyzer/static/analyzer/style.css", "@media (min-width: 992px)", 10, "The side column", ["On a wide screen, `grid` puts the menu on the left and the page on the right.", "On a phone, the normal Bootstrap menu stays."]),
              ("analyzer/templates/analyzer/home.html", '<ol class="history">', 8, "Steps like a work history", ["The loop makes one list item for each step.", "CSS adds the line and the small circles."])],
        build=["Create `analyzer/static/analyzer/style.css`.", "Add `{% load static %}` at the top of `base.html`.", "Link the fonts and your CSS after the Bootstrap link.", "Put the menu and the page inside `<div class=\"sheet\">`.", "Redesign `home.html` with steps on the left and skills on the right."],
        expected=["The app looks like a white CV page on a desk", "The menu is a dark column on the left", "An example skill list and a stamp are on the right"],
        task=["Create a CSS file inside the app's static folder.", "Load it in the base template.", "Make the page look like a printed CV with a side column.", "Show the three steps like the work history of a CV."],
        done=["Your own colours and fonts are visible", "On a small mobile screen, the menu moves to the top"]),
}
