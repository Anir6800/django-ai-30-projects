import kit
from kit import M, T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.append(M, '''

class NoteSet(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notes"
    )
    lecture = models.ForeignKey(Lecture, on_delete=models.CASCADE)
    summary = models.JSONField(default=list)
    sections = models.JSONField(default=list)
    questions = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Notes: {self.lecture.title}"


class QuizResult(models.Model):
    notes = models.ForeignKey(NoteSet, on_delete=models.CASCADE, related_name="results")
    answers = models.JSONField(default=list)
    score = models.PositiveSmallIntegerField(help_text="Percent")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.notes}: {self.score}%"
''')
    o.run("manage.py", "makemigrations", "lectures", "-n", "notes_quiz")
    o.write("lectures/services/study.py", '''
"""Creates and saves notes, and checks quiz answers."""
from lectures.models import NoteSet, QuizResult

from .ai import get_notes


def create_notes(user, lecture):
    notes, source = get_notes(lecture.transcript)
    return NoteSet.objects.create(owner=user, lecture=lecture, source=source, **notes)


def check_quiz(notes, answers):
    """answers has one text for every question, in the same order."""
    pairs = list(zip(notes.questions, answers))
    correct = sum(question["answer"] == answer for question, answer in pairs)
    score = round(100 * correct / len(pairs)) if pairs else 0
    return QuizResult.objects.create(notes=notes, answers=answers, score=score)
''')
    o.replace(V, "import Lecture\n", "import Lecture, NoteSet\n")
    o.replace(V, "import get_notes, get_transcript\n", "import get_transcript\nfrom .services.study import check_quiz, create_notes\n")
    o.replace(V, '''@login_required
def lecture_notes(request, pk):''', '''@login_required
@require_POST
def lecture_notes(request, pk):''')
    o.replace(V, '''    notes, source = get_notes(lecture.transcript)
    context = {"lecture": lecture, "notes": {**notes, "source": source}}
    return render(request, "lectures/lecture_notes.html", context)
''', '''    notes = create_notes(request.user, lecture)
    return redirect("notes_detail", pk=notes.pk)
''')
    o.append(V, '''

@login_required
def notes_list(request):
    notes = request.user.notes.select_related("lecture__subject").prefetch_related("results")
    return render(request, "lectures/notes_list.html", {"notes": notes})


@login_required
def notes_detail(request, pk):
    notes = get_object_or_404(NoteSet, pk=pk, owner=request.user)
    if request.method == "POST":
        count = len(notes.questions)
        answers = [request.POST.get(f"q{i}", "")[:200] for i in range(count)]
        result = check_quiz(notes, answers)
        messages.success(request, f"Quiz saved. Your score is {result.score}%.")
        return redirect("notes_detail", pk=notes.pk)
    result = None if "again" in request.GET else notes.results.first()
    checked = zip(notes.questions, result.answers) if result else []
    context = {"notes": notes, "result": result, "checked": checked}
    return render(request, "lectures/notes_detail.html", context)


@login_required
def notes_delete(request, pk):
    notes = get_object_or_404(NoteSet, pk=pk, owner=request.user)
    if request.method == "POST":
        notes.delete()
        messages.success(request, "Notes deleted.")
        return redirect("notes_list")
    return render(request, "lectures/confirm_delete.html", {"object": notes})
''')
    o.replace(U, '''name="lecture_transcribe"),
''', '''name="lecture_transcribe"),
    path("notes/", views.notes_list, name="notes_list"),
    path("notes/<int:pk>/", views.notes_detail, name="notes_detail"),
    path("notes/<int:pk>/delete/", views.notes_delete, name="notes_delete"),
''')
    o.replace(T + "lecture_detail.html", '''        <a class="btn btn-brand mb-3" href="{% url 'lecture_notes' lecture.pk %}">Make notes</a>
''', '''        <form method="post" action="{% url 'lecture_notes' lecture.pk %}" class="mb-3">
          {% csrf_token %}
          <button class="btn btn-brand" type="submit">Make notes</button>
          <span class="form-text">With a Gemini key the text is sent to Google.</span>
        </form>
''')
    (o.root / "lectures/templates/lectures/lecture_notes.html").unlink()
    o.write(T + "notes_detail.html", '''
{% extends "lectures/base.html" %}

{% block title %}Notes | Lecture Notes{% endblock %}

{% block content %}
<a href="{% url 'notes_list' %}">Back to my notes</a>
<h1 class="h3 mt-3">{{ notes }}</h1>
{% include "lectures/_notes.html" %}
<div class="card card-body mb-3">
  {% include "lectures/_quiz.html" %}
</div>
<a class="btn btn-outline-danger btn-sm" href="{% url 'notes_delete' notes.pk %}">Delete</a>
{% endblock %}
''')
    o.write(T + "_quiz.html", '''
{% if result %}
  <h2 class="h5">Quiz result: {{ result.score }}%</h2>
  {% for question, answer in checked %}
  <p class="mb-1">{{ forloop.counter }}. {{ question.text }}</p>
  <p>
    {% if answer == question.answer %}
      <span class="badge text-bg-success">Correct</span> {{ answer }}
    {% else %}
      <span class="badge text-bg-danger">Wrong</span> {{ answer|default:"No answer" }}.
      The correct answer is <strong>{{ question.answer }}</strong>.
    {% endif %}
  </p>
  {% endfor %}
  <p class="mb-0"><a href="?again=1">Take the quiz again</a></p>
{% elif notes.questions %}
  <h2 class="h5">Quiz</h2>
  <form method="post" action="{% url 'notes_detail' notes.pk %}">
    {% csrf_token %}
    {% for question in notes.questions %}
    <fieldset class="mb-3">
      <legend class="fs-6">{{ forloop.counter }}. {{ question.text }}</legend>
      {% for option in question.options %}
      <label class="me-3">
        <input type="radio" name="q{{ forloop.parentloop.counter0 }}" value="{{ option }}"> {{ option }}
      </label>
      {% endfor %}
    </fieldset>
    {% endfor %}
    <button class="btn btn-brand" type="submit">Check my answers</button>
  </form>
{% else %}
  <p class="mb-0">This lecture is too short for a quiz.</p>
{% endif %}
''')
    o.write(T + "notes_list.html", '''
{% extends "lectures/base.html" %}

{% block title %}My notes | Lecture Notes{% endblock %}

{% block content %}
<h1 class="h3">My notes</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Lecture</th><th>Subject</th><th>Last quiz</th><th></th></tr></thead>
    <tbody>
      {% for item in notes %}
      <tr>
        <td>{{ item.created_at|date:"d M Y" }}</td>
        <td>{{ item.lecture.title }}</td>
        <td>{{ item.lecture.subject }}</td>
        <td><strong>{% with last=item.results.all.0 %}{% if last %}{{ last.score }}%{% else %}Not taken{% endif %}{% endwith %}</strong></td>
        <td><a href="{% url 'notes_detail' item.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No notes found. <a href="{% url 'lecture_list' %}">Choose a lecture</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    kit.nav_after(o, "Upload audio", "My notes", "notes_list")
    o.replace("lectures/admin.py", "import Lecture, Subject", "import Lecture, NoteSet, QuizResult, Subject")
    o.append("lectures/admin.py", '''

@admin.register(NoteSet)
class NoteSetAdmin(admin.ModelAdmin):
    list_display = ["lecture", "owner", "source", "created_at"]


@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ["notes", "score", "created_at"]
''')


LESSON = dict(
    title="Save notes and quiz results",
    goal="Save every set of notes, let students answer the quiz, and keep each quiz score.",
    outcomes=["Save lists with JSONField", "Check answers on the server", "Show old notes and results"],
    analogy="A teacher keeps both your notebook and your test marks. Next month you can open the notebook again and see if your marks have improved.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("require_POST", "A decorator that refuses to run a view from a plain link.")],
    code=[("lectures/services/study.py", "def create_notes", 3, "Make and save", ["Notes come from Gemini or from our own code.", "`**notes` fills summary, sections and questions."]),
          ("lectures/services/study.py", "def check_quiz", 6, "Mark the quiz", ["`zip` puts each question beside its answer.", "`sum` counts the `True` values."]),
          ("lectures/views.py", "def notes_detail", 9, "Receive the answers", ["Only the owner can open or answer.", "`q0`, `q1` and so on are the names of the radio buttons.", "The server checks the answers, not JavaScript."])],
    run=kit.RUN, open="http://127.0.0.1:8000/notes/",
    build=["Create the `NoteSet` and `QuizResult` models and migrate.", "Write `services/study.py`.", "Change Make notes to a POST button.", "Add list, detail and delete pages. Remove `lecture_notes.html`.", "Create `_quiz.html` with radio buttons.", "Add My notes to the menu."],
    expected=["Make notes opens a saved page", "The quiz shows Correct or Wrong for every answer", "My notes lists the last quiz score"],
    mistakes=[("`no such table: lectures_noteset`", "Run `makemigrations` and `migrate`."),
              ("`405 Method Not Allowed`", "Make notes must be a POST form, not a link."),
              ("You can choose two answers", "All radio buttons of one question need the same `name`.")],
    task=["Create models for notes and quiz results.", "Save the notes when the button is pressed.", "Check the quiz on the server and save the score.", "Create a My notes page."],
    done=["Your quiz score is still there after you log in again", "Another user cannot open your notes"],
    extra="Show all old scores of one quiz, not only the last one.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we check the quiz on the server?", "A user can change JavaScript and HTML in the browser."),
          ("Why is Make notes a POST button?", "It creates a new row in the database.")])
