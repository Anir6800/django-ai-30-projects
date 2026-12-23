import kit
from kit import M, T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.replace(M, '''    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.role} interview"
''', '''    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField(default=0)
    feedback = models.TextField(blank=True)
    feedback_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.role} interview"
''')
    o.replace(M, '''    answered = models.BooleanField(default=False)
''', '''    answered = models.BooleanField(default=False)
    score = models.PositiveSmallIntegerField(default=0)
    found = models.JSONField(default=list)
    missed = models.JSONField(default=list)
    words = models.PositiveIntegerField(default=0)
    fillers = models.PositiveIntegerField(default=0)
''')
    o.run("manage.py", "makemigrations", "interview", "-n", "results")
    S = "interview/services/session.py"
    o.replace(S, '"""Starts an interview and finds the next question."""\nimport random\n\nfrom interview.models import Answer, Interview\n',
              '"""Starts an interview, finds the next question and saves the result."""\nimport random\n\nfrom django.utils import timezone\n\nfrom interview.models import Answer, Interview\n\nfrom .ai import get_feedback\nfrom .scorer import review\n')
    o.append(S, '''

def finish_interview(interview):
    """Marks all answers, gets feedback once and saves everything."""
    answers = list(interview.answers.all())
    result = review(answers)
    for answer, marks in zip(answers, result["answers"]):
        for name in ["score", "found", "missed", "words", "fillers"]:
            setattr(answer, name, marks[name])
        answer.save()
    interview.score = result["score"]
    interview.feedback, interview.feedback_source = get_feedback(interview.role, result)
    interview.finished_at = timezone.now()
    interview.save()
''')
    o.replace(V, "from .services.ai import get_feedback\nfrom .services.scorer import review\nfrom .services.session import next_answer, start_interview\n", "from .services.session import finish_interview, next_answer, start_interview\n")
    o.replace(V, '''    """Opens the next question, or the result when no question is left."""
    answer = next_answer(interview)
    if answer:
        return redirect("interview_question", pk=interview.pk, number=answer.number)
''', '''    """Opens the next question. After the last one it saves the result and opens it."""
    answer = next_answer(interview)
    if answer:
        return redirect("interview_question", pk=interview.pk, number=answer.number)
    if not interview.finished_at:
        finish_interview(interview)
''')
    o.replace(V, '''    answer = get_object_or_404(interview.answers, number=number)
''', '''    if interview.finished_at:
        return redirect("interview_detail", pk=interview.pk)  # answers are locked now
    answer = get_object_or_404(interview.answers, number=number)
''')
    o.replace(V, '''    if next_answer(interview):
        return go_next(interview)  # the interview is not finished yet
    result = review(interview.answers.all())
    result["feedback"], result["feedback_source"] = get_feedback(interview.role, result)
    context = {"interview": interview, "result": result, "answers": result["answers"]}
    return render(request, "interview/interview_detail.html", context)
''', '''    if not interview.finished_at:
        return go_next(interview)
    context = {"interview": interview, "result": interview, "answers": interview.answers.all()}
    return render(request, "interview/interview_detail.html", context)


@login_required
def interview_list(request):
    interviews = request.user.interviews.select_related("role")
    return render(request, "interview/interview_list.html", {"interviews": interviews})


@login_required
def interview_delete(request, pk):
    interview = get_object_or_404(Interview, pk=pk, owner=request.user)
    if request.method == "POST":
        interview.delete()
        messages.success(request, "Interview deleted.")
        return redirect("interview_list")
    return render(request, "interview/confirm_delete.html", {"object": interview})
''')
    o.replace(U, '''    path("interviews/start/",''', '''    path("interviews/", views.interview_list, name="interview_list"),
    path("interviews/<int:pk>/delete/", views.interview_delete, name="interview_delete"),
    path("interviews/start/",''')
    o.replace(T + "interview_detail.html", '''<h1 class="h3">{{ interview }}</h1>
''', '''<a href="{% url 'interview_list' %}">Back to history</a>
<h1 class="h3 mt-3">{{ interview }}</h1>
<p class="text-secondary">{{ interview.finished_at|date:"d M Y, h:i A" }}</p>
''')
    o.replace(T + "interview_detail.html", '''Start a new interview</a>
''', '''Start a new interview</a>
<a class="btn btn-outline-danger" href="{% url 'interview_delete' interview.pk %}">Delete</a>
''')
    o.write(T + "interview_list.html", '''
{% extends "interview/base.html" %}

{% block title %}History | Mock Interview Room{% endblock %}

{% block content %}
<h1 class="h3">My interviews</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Role</th><th>Score</th><th></th></tr></thead>
    <tbody>
      {% for interview in interviews %}
      <tr>
        <td>{{ interview.created_at|date:"d M Y" }}</td>
        <td>{{ interview.role }}</td>
        <td><strong>{% if interview.finished_at %}{{ interview.score }}%{% else %}Not finished{% endif %}</strong></td>
        <td><a href="{% url 'interview_detail' interview.pk %}">{% if interview.finished_at %}Open{% else %}Continue{% endif %}</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="4">No interviews yet. <a href="{% url 'interview_start' %}">Start one</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    kit.nav_after(o, "Interview", "History", "interview_list")
    o.replace("interview/admin.py", '["role", "owner", "created_at"]', '["role", "owner", "score", "feedback_source", "created_at"]')


LESSON = dict(
    title="Save results and show history",
    goal="Save every interview with its marks, so students can open old results and see their progress.",
    outcomes=["Save lists with JSONField", "Ask the AI only once per interview", "Continue an unfinished interview"],
    analogy="A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, so the view stays short."),
              ("State", "`finished_at` is empty while the interview is running and has a time when it is done.")],
    code=[("interview/services/session.py", "def finish_interview", 13, "Mark and save", ["`zip` walks through answers and marks together. `setattr` fills each field.", "The feedback is requested once and saved."]),
          ("interview/views.py", "def go_next", 8, "Finish after the last question", ["If a question is left, open it.", "If not, save the result only once."]),
          ("interview/views.py", "def interview_list", 3, "Fast history", ["Only the user's own interviews are read.", "`select_related` avoids one extra query per row."])],
    run=kit.RUN, open="http://127.0.0.1:8000/interviews/",
    build=["Add the result fields to `Interview` and `Answer`, then migrate.", "Write `finish_interview`.", "Call it in `go_next` after the last question.", "Lock the answers after the interview is finished.", "Add list and delete pages.", "Add History to the menu."],
    expected=["History lists every interview with its score", "An unfinished interview shows Continue", "Refreshing a result does not ask the AI again"],
    mistakes=[("`no such column: score`", "Run `makemigrations` and `migrate`."),
              ("Interviews of all users are visible", "Use `request.user.interviews`, not `Interview.objects.all()`."),
              ("Old interviews show 0%", "They were made before today's change. Start a new one.")],
    task=["Save the score and points of every answer.", "Save the feedback and the finish time.", "Create a history page with Open and Continue.", "Allow the owner to delete an interview."],
    done=["Two interviews appear in the history", "Another user cannot open your result"],
    extra="Show the change in score compared with the previous interview for the same role.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("How do we know that an interview is finished?", "finished_at has a value."),
          ("Why do we save the AI feedback?", "To avoid asking again on every refresh.")])
