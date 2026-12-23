from common import lesson, nav
from text import P

T = "plantid/templates/plantid/"

def code(o):
    M, V = "plantid/models.py", "plantid/views.py"
    o.append(M, '''

class Identification(models.Model):
    CONFIDENCE = [("good", "Good"), ("fair", "Fair"), ("low", "Low")]

    leaf = models.ForeignKey(LeafPhoto, on_delete=models.CASCADE, related_name="results")
    leaf_colour = models.CharField(max_length=10, choices=COLOURS, blank=True)
    confidence = models.CharField(max_length=5, choices=CONFIDENCE)
    opinion = models.TextField(blank=True)
    opinion_source = models.CharField(max_length=10, default="demo")
    chosen_plant = models.ForeignKey(
        Plant, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Result for {self.leaf}"


class Match(models.Model):
    """One of the three closest plants in a result."""

    result = models.ForeignKey(Identification, on_delete=models.CASCADE, related_name="matches")
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField()
    reasons = models.CharField(max_length=60)

    class Meta:
        ordering = ["-score", "id"]
''')
    o.run("manage.py", "makemigrations", "plantid", "-n", "results")
    o.write("plantid/services/search.py", '''
"""One full search for a leaf photo. The result is saved."""
from plantid.models import Identification, Match, Plant

from .ai import get_opinion
from .identify import find_matches, get_confidence
from .leaf_colour import read_colour
from .photos import open_photo


def run_identification(leaf):
    with leaf.photo.open("rb") as file:
        colour = read_colour(open_photo(file))
    answers = {
        "leaf_shape": leaf.leaf_shape, "leaf_edge": leaf.leaf_edge,
        "leaf_size": leaf.leaf_size, "leaf_smell": leaf.leaf_smell, "leaf_colour": colour,
    }
    matches = find_matches(answers, Plant.objects.visible_to(leaf.owner))
    opinion, source = get_opinion(leaf, matches)
    result = Identification.objects.create(
        leaf=leaf, leaf_colour=colour, confidence=get_confidence(matches),
        opinion=opinion, opinion_source=source,
    )
    for match in matches:
        Match.objects.create(result=result, **match)
    return result
''')
    text = (o.root / V).read_text()
    start = text.index('    with leaf.photo.open("rb") as file:')
    o.replace(V, text[start:], '''    result = run_identification(leaf)
    return redirect("result_detail", pk=result.pk)


@login_required
def result_list(request):
    results = Identification.objects.filter(leaf__owner=request.user)
    results = results.select_related("leaf", "chosen_plant").prefetch_related("matches__plant")
    return render(request, "plantid/result_list.html", {"results": results})


@login_required
def result_detail(request, pk):
    result = get_object_or_404(Identification, pk=pk, leaf__owner=request.user)
    matches = result.matches.select_related("plant")
    context = {"result": result, "leaf": result.leaf, "matches": matches}
    return render(request, "plantid/result.html", context)


@login_required
@require_POST
def result_choose(request, pk, match_pk):
    result = get_object_or_404(Identification, pk=pk, leaf__owner=request.user)
    match = get_object_or_404(result.matches, pk=match_pk)
    result.chosen_plant = match.plant
    result.save(update_fields=["chosen_plant"])
    messages.success(request, f"Saved: this is {match.plant}.")
    return redirect("result_detail", pk=result.pk)


@login_required
def result_delete(request, pk):
    result = get_object_or_404(Identification, pk=pk, leaf__owner=request.user)
    if request.method == "POST":
        result.delete()
        messages.success(request, "Result deleted.")
        return redirect("result_list")
    return render(request, "plantid/confirm_delete.html", {"object": result})
''')
    o.replace(V, "import LeafPhoto, Plant\nfrom .services.ai import get_opinion\nfrom .services.identify import find_matches, get_confidence\nfrom .services.leaf_colour import read_colour\nfrom .services.photos import open_photo\n", "import Identification, LeafPhoto, Plant\nfrom .services.search import run_identification\n")
    o.replace("plantid/urls.py", '''name="leaf_identify"),
''', '''name="leaf_identify"),
    path("history/", views.result_list, name="result_list"),
    path("history/<int:pk>/", views.result_detail, name="result_detail"),
    path("history/<int:pk>/choose/<int:match_pk>/", views.result_choose, name="result_choose"),
    path("history/<int:pk>/delete/", views.result_delete, name="result_delete"),
''')
    o.replace(T + "result.html", '''<a href="{% url 'leaf_detail' leaf.pk %}">Back to the leaf</a>
''', '''<a href="{% url 'result_list' %}">Back to history</a>
''')
    o.replace(T + "result.html", '''{% endif %}
    </p>
  </div>''', '''{% endif %}
      <br>{{ result.created_at|date:"d M Y, h:i A" }} | <a href="{% url 'leaf_detail' leaf.pk %}">Open the photo</a>
    </p>
  </div>''')
    o.replace(T + "result.html", '''        <a href="{% url 'plant_detail' match.plant.pk %}">Leaf and care tips</a>
''', '''        {% if match.plant_id == result.chosen_plant_id %}
        <span class="badge text-bg-success">Your choice</span>
        {% else %}
        <form method="post" action="{% url 'result_choose' result.pk match.pk %}" class="d-inline">
          {% csrf_token %}
          <button class="btn btn-outline-secondary btn-sm" type="submit">This is my plant</button>
        </form>
        {% endif %}
        <a class="btn btn-link btn-sm" href="{% url 'plant_detail' match.plant.pk %}">Leaf and care tips</a>
''')
    o.replace(T + "result.html", '''{% include "plantid/_safety_note.html" %}
''', '''{% include "plantid/_safety_note.html" %}
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'result_delete' result.pk %}">Delete</a>
''')
    o.write(T + "result_list.html", '''
{% extends "plantid/base.html" %}

{% block title %}History | Leaf Finder{% endblock %}

{% block content %}
<h1 class="h3">My history</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Leaf</th><th>Closest plant</th><th>Confidence</th><th>Your choice</th><th></th></tr></thead>
    <tbody>
      {% for result in results %}
      <tr>
        <td>{{ result.created_at|date:"d M Y" }}</td>
        <td>{{ result.leaf }}</td>
        <td>{% with best=result.matches.all.0 %}{% if best %}{{ best.plant.name }}, {{ best.score }} of 100{% else %}-{% endif %}{% endwith %}</td>
        <td>{{ result.get_confidence_display }}</td>
        <td>{{ result.chosen_plant.name|default:"Not chosen" }}</td>
        <td><a href="{% url 'result_detail' result.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="6">No results yet. <a href="{% url 'leaf_upload' %}">Upload a leaf photo</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    nav(o, P, "History", "result_list")
    o.replace("plantid/admin.py", "import LeafPhoto,", "import Identification, LeafPhoto,")
    o.append("plantid/admin.py", '''

@admin.register(Identification)
class IdentificationAdmin(admin.ModelAdmin):
    list_display = ["leaf", "confidence", "chosen_plant", "opinion_source", "created_at"]
    list_filter = ["confidence"]
''')

LESSON = lesson(
    title="Save results and choose your plant",
    goal="Save every search with its three plants, show a history and let the user confirm the right plant.",
    outcomes=["Save one result with many matches", "Move shared logic to a service", "Let the user make the final choice"],
    analogy="Three friends suggest a name for your plant. You write all three names in your notebook, look at the real plant and then put a tick next to the right one.",
    concepts=[("One to many", "One result has three matches. Each match is a row that points to its result."),
              ("SET_NULL", "If a plant is deleted, the result stays and only the choice becomes empty."),
              ("Service function", "One function that does the full job, used by pages and later by the API.")],
    code=[("plantid/services/search.py", "    result = Identification", 7, "Save one result and its matches", ["First the result, then its matches.", "`**match` fills plant, score and reasons."]),
          ("plantid/views.py", "def leaf_identify", 4, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("plantid/views.py", "def result_choose", 7, "The user makes the final choice", ["`result.matches` allows only one of these three plants.", "`leaf__owner` stops other users."])],
    open="http://127.0.0.1:8000/leaves/",
    build=["Create the `Identification` and `Match` models and migrate.", "Write `run_identification` in `services/search.py`.", "Make the `leaf_identify` view save and redirect.", "Add list, detail, choose and delete views.", "Add History to the menu."],
    expected=["Find the plant opens a saved result page", "This is my plant shows a Your choice badge", "History shows the closest plant and your choice"],
    mistakes=[("`got an unexpected keyword argument`", "The keys of `match` must be the same as the field names of `Match`."),
              ("`no such table: plantid_match`", "Run `makemigrations` and `migrate`."),
              ("Results of all users are visible", "Filter with `leaf__owner=request.user`.")],
    task=["Create models for a result and its matches.", "Save every search automatically.", "Create a history page and a result page.", "Let the user choose the right plant.", "Allow the owner to delete a result."],
    done=["Your choice is still there after you log in again", "Another user cannot open your result"],
    extra="Add a button None of these, so the user can say that all three are wrong.",
    quiz=[("Why do we save the matches in their own table?", "One result has many matches, and each one links to a plant."),
          ("What does SET_NULL do?", "It empties the link when the linked row is deleted."),
          ("Why does the user choose the final plant?", "The user can see the whole plant, and the app sees only a few facts.")])
