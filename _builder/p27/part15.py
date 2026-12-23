import kit
from kit import M, T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.append(M, '''

class Attempt(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attempts"
    )
    phrase = models.ForeignKey(Phrase, on_delete=models.CASCADE)
    said = models.CharField(max_length=300)
    by_voice = models.BooleanField(default=False)
    score = models.PositiveSmallIntegerField()
    words = models.JSONField(default=list)
    missed = models.JSONField(default=list)
    tip = models.TextField(blank=True)
    tip_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.phrase}: {self.score}%"
''')
    o.run("manage.py", "makemigrations", "speaking", "-n", "attempt")
    o.write("speaking/services/practice.py", '''
"""Checks one attempt and saves it."""
from speaking.models import Attempt

from .ai import get_tip
from .compare import compare


def save_attempt(user, phrase, said, by_voice=False):
    result = compare(phrase.text, said)
    tip, source = get_tip(phrase, result)
    return Attempt.objects.create(
        owner=user, phrase=phrase, said=said, by_voice=by_voice,
        tip=tip, tip_source=source, **result,
    )
''')
    o.replace(V, "import Phrase\nfrom .services.ai import get_tip\nfrom .services.compare import compare\n", "import Attempt, Phrase\nfrom .services.practice import save_attempt\n")
    o.replace(V, '''    context = {"phrase": phrase, "form": form}
    if request.method == "POST" and form.is_valid():
        said = form.cleaned_data["said"]
        result = compare(phrase.text, said)
        tip, source = get_tip(phrase, result)
        context["result"] = {**result, "said": said, "tip": tip, "tip_source": source}
    return render(request, "speaking/practice.html", context)
''', '''    if request.method == "POST" and form.is_valid():
        attempt = save_attempt(request.user, phrase, **form.cleaned_data)
        return redirect("attempt_detail", pk=attempt.pk)
    return render(request, "speaking/practice.html", {"phrase": phrase, "form": form})


@login_required
def attempt_list(request):
    attempts = request.user.attempts.select_related("phrase__language")
    return render(request, "speaking/attempt_list.html", {"attempts": attempts})


@login_required
def attempt_detail(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk, owner=request.user)
    context = {"result": attempt, "phrase": attempt.phrase}
    return render(request, "speaking/attempt_detail.html", context)


@login_required
def attempt_delete(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk, owner=request.user)
    if request.method == "POST":
        attempt.delete()
        messages.success(request, "Attempt deleted.")
        return redirect("attempt_list")
    return render(request, "speaking/confirm_delete.html", {"object": attempt})
''')
    o.replace(U, '''name="phrase_practice"),
''', '''name="phrase_practice"),
    path("history/", views.attempt_list, name="attempt_list"),
    path("history/<int:pk>/", views.attempt_detail, name="attempt_detail"),
    path("history/<int:pk>/delete/", views.attempt_delete, name="attempt_delete"),
''')
    o.replace(T + "practice.html", '''    {% if result %}
      <div class="mt-3">{% include "speaking/_result.html" %}</div>
    {% endif %}
''', "")
    o.write(T + "attempt_detail.html", '''
{% extends "speaking/base.html" %}

{% block title %}Result | Speak Better{% endblock %}

{% block content %}
<a href="{% url 'attempt_list' %}">Back to history</a>
<h1 class="h3 mt-3" lang="{{ phrase.language.code }}">{{ phrase.text }}</h1>
<p class="text-secondary">
  {{ phrase.meaning }} | {{ result.created_at|date:"d M Y, h:i A" }} | {% if result.by_voice %}Voice{% else %}Typed{% endif %}
</p>
{% include "speaking/_result.html" %}
<a class="btn btn-brand" href="{% url 'phrase_practice' phrase.pk %}">Try again</a>
<a class="btn btn-outline-danger" href="{% url 'attempt_delete' result.pk %}">Delete</a>
{% endblock %}
''')
    o.write(T + "attempt_list.html", '''
{% extends "speaking/base.html" %}

{% block title %}History | Speak Better{% endblock %}

{% block content %}
<h1 class="h3">My practice</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Language</th><th>Phrase</th><th>Score</th><th></th></tr></thead>
    <tbody>
      {% for attempt in attempts %}
      <tr>
        <td>{{ attempt.created_at|date:"d M Y" }}</td>
        <td>{{ attempt.phrase.language }}</td>
        <td lang="{{ attempt.phrase.language.code }}">{{ attempt.phrase }}</td>
        <td><strong>{{ attempt.score }}%</strong></td>
        <td><a href="{% url 'attempt_detail' attempt.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No attempts found. <a href="{% url 'phrase_list' %}">Choose a phrase</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    kit.nav_block(o, "History", "attempt_list")
    o.replace("speaking/admin.py", "import Language, Phrase", "import Attempt, Language, Phrase")
    o.append("speaking/admin.py", '''

@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ["phrase", "owner", "score", "by_voice", "tip_source", "created_at"]
''')


LESSON = dict(
    title="Save attempts and show history",
    goal="Save every attempt, so students can open old results and see their progress.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Read related tables quickly"],
    analogy="A sports coach writes down every practice time. One number says little, but the full list shows if the player is getting better.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("select_related", "Reads linked rows in one database query.")],
    code=[("speaking/services/practice.py", "def save_attempt", 7, "One function for the full job", ["Compare, get a tip, save.", "`**result` fills score, words and missed."]),
          ("speaking/views.py", "def phrase_practice", 7, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("speaking/views.py", "def attempt_list", 3, "Fast history", ["Only the user's own attempts are read.", "`phrase__language` reads the phrase and its language together."])],
    run=kit.RUN, open="http://127.0.0.1:8000/history/",
    build=["Create the `Attempt` model and migrate.", "Write `services/practice.py`.", "Make the practice view save and redirect.", "Add list, detail and delete pages.", "Add a Try again button.", "Add History to the menu."],
    expected=["After Check you go to a saved result page", "History lists every attempt with its score", "Results are still there after you log in again"],
    mistakes=[("`no such table: speaking_attempt`", "Run `makemigrations` and `migrate`."),
              ("Attempts of all users are visible", "Use `request.user.attempts`, not `Attempt.objects.all()`."),
              ("Deleting a phrase also removes its attempts", "This is what `CASCADE` does. It is expected here.")],
    task=["Create an Attempt model that stores the text, score and words.", "Save every attempt automatically.", "Create a history page and a result page.", "Allow the owner to delete an attempt."],
    done=["Two attempts appear in the history", "Another user cannot open your result"],
    extra="Show the best score of each phrase on the phrase's page.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("What does CASCADE mean?", "When the parent row is deleted, its linked rows are deleted too."),
          ("Why use select_related?", "To avoid a separate query for each row.")])
