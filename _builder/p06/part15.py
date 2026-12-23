from common import lesson, nav
from text import P

T = "plantcare/templates/plantcare/"

def code(o):
    M, V = "plantcare/models.py", "plantcare/views.py"
    o.append(M, '''

class Checkup(models.Model):
    RESULTS = [
        ("brown", "Brown areas"), ("yellow", "Yellow areas"), ("white", "White areas"),
        ("none", "No clear sign"), ("unclear", "Photo not clear"),
    ]

    leaf = models.ForeignKey(LeafPhoto, on_delete=models.CASCADE, related_name="checkups")
    sign = models.CharField(max_length=10, choices=RESULTS)
    confidence = models.CharField(max_length=10)
    shares = models.JSONField(default=dict)
    diseases = models.ManyToManyField(Disease, blank=True)
    advice = models.TextField(blank=True)
    advice_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.leaf.crop}: {self.get_sign_display()}"
''')
    o.run("manage.py", "makemigrations", "plantcare", "-n", "checkup")
    o.write("plantcare/services/checkup.py", '''
"""Runs one full check of a leaf photo and saves it."""
from plantcare.models import Checkup, Disease

from .ai import get_advice
from .leaf_colours import check_leaf
from .photos import open_photo


def run_checkup(leaf):
    with leaf.photo.open("rb") as file:
        result = check_leaf(open_photo(file))
    diseases = Disease.objects.visible_to(leaf.owner).filter(
        crop=leaf.crop, main_sign=result["sign"]
    )
    advice, source = get_advice(leaf, result, diseases)
    checkup = Checkup.objects.create(
        leaf=leaf, advice=advice, advice_source=source, **result
    )
    checkup.diseases.set(diseases)
    return checkup
''')
    text = (o.root / V).read_text()
    start = text.index('    with leaf.photo.open("rb") as file:')
    o.replace(V, text[start:], '''    checkup = run_checkup(leaf)
    return redirect("checkup_detail", pk=checkup.pk)


@login_required
def checkup_list(request):
    checkups = Checkup.objects.filter(leaf__owner=request.user).select_related("leaf__crop")
    return render(request, "plantcare/checkup_list.html", {"checkups": checkups})


@login_required
def checkup_detail(request, pk):
    checkup = get_object_or_404(Checkup, pk=pk, leaf__owner=request.user)
    diseases = checkup.diseases.all()
    context = {"result": checkup, "leaf": checkup.leaf, "diseases": diseases}
    return render(request, "plantcare/result.html", context)


@login_required
def checkup_delete(request, pk):
    checkup = get_object_or_404(Checkup, pk=pk, leaf__owner=request.user)
    if request.method == "POST":
        checkup.delete()
        messages.success(request, "Result deleted.")
        return redirect("checkup_list")
    return render(request, "plantcare/confirm_delete.html", {"object": checkup})
''')
    o.replace(V, "import Disease, LeafPhoto\nfrom .services.ai import get_advice\nfrom .services.leaf_colours import check_leaf\nfrom .services.photos import open_photo\n", "import Checkup, Disease, LeafPhoto\nfrom .services.checkup import run_checkup\n")
    o.replace("plantcare/urls.py", '''name="leaf_check"),
''', '''name="leaf_check"),
    path("history/", views.checkup_list, name="checkup_list"),
    path("history/<int:pk>/", views.checkup_detail, name="checkup_detail"),
    path("history/<int:pk>/delete/", views.checkup_delete, name="checkup_delete"),
''')
    o.replace(T + "result.html", '''<a href="{% url 'leaf_detail' leaf.pk %}">Back to the photo</a>
<h1 class="h3 mt-3">Result for {{ leaf }}</h1>
''', '''<a href="{% url 'checkup_list' %}">Back to history</a>
<h1 class="h3 mt-3">Result for {{ leaf }}</h1>
<p class="text-secondary">
  {{ result.created_at|date:"d M Y, h:i A" }} | <a href="{% url 'leaf_detail' leaf.pk %}">Open the photo</a>
</p>
''')
    o.replace(T + "result.html", '''{% include "plantcare/_expert_note.html" %}
''', '''{% include "plantcare/_expert_note.html" %}
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'checkup_delete' result.pk %}">Delete</a>
''')
    o.write(T + "checkup_list.html", '''
{% extends "plantcare/base.html" %}

{% block title %}History | Plant Doctor{% endblock %}

{% block content %}
<h1 class="h3">My history</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Leaf</th><th>Result</th><th>Green</th><th></th></tr></thead>
    <tbody>
      {% for checkup in checkups %}
      <tr>
        <td>{{ checkup.created_at|date:"d M Y" }}</td>
        <td>{{ checkup.leaf }}</td>
        <td>{% include "plantcare/_sign.html" with sign=checkup.sign label=checkup.get_sign_display %}</td>
        <td>{% if checkup.shares %}<strong>{{ checkup.shares.green }}%</strong>{% else %}-{% endif %}</td>
        <td><a href="{% url 'checkup_detail' checkup.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No results yet. <a href="{% url 'leaf_upload' %}">Upload a leaf photo</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    nav(o, P, "History", "checkup_list")
    o.replace("plantcare/admin.py", "import Crop,", "import Checkup, Crop,")
    o.append("plantcare/admin.py", '''

@admin.register(Checkup)
class CheckupAdmin(admin.ModelAdmin):
    list_display = ["leaf", "sign", "confidence", "advice_source", "created_at"]
    list_filter = ["sign"]
''')

LESSON = lesson(
    title="Save results and show history",
    goal="Save every check so users can compare how a plant changes over time.",
    outcomes=["Save a dictionary with JSONField", "Link many rows with ManyToManyField", "Move shared logic to a service"],
    analogy="A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it. We keep such a file for each plant.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary, such as the colour shares."),
              ("ManyToManyField", "Links many rows on both sides. One result can have many diseases, and one disease many results."),
              ("Service function", "One function that does the full job, used by pages and later by the API.")],
    code=[("plantcare/services/checkup.py", "def run_checkup", 12, "One function for the full job", ["Check the colours, get advice, save.", "`**result` fills sign, confidence and shares.", "The linked diseases are added on the next line."]),
          ("plantcare/views.py", "def leaf_check", 4, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("plantcare/views.py", "def checkup_detail", 5, "Only the owner's results", ["`leaf__owner` follows the link from the result to the leaf and its owner.", "Other users get a 404."])],
    open="http://127.0.0.1:8000/leaves/",
    build=["Create the `Checkup` model and migrate.", "Write `services/checkup.py`.", "Make the `leaf_check` view save and redirect.", "Add list, detail and delete pages.", "Add History to the menu."],
    expected=["After Check this leaf you go to a saved result page", "History lists every result with its share of green", "Results are still there after you log in again"],
    mistakes=[("`no such table: plantcare_checkup`", "Run `makemigrations` and `migrate`."),
              ("`needs to have a value for field id` for diseases", "Save the result first, then use `diseases.set(...)`."),
              ("Results of all users are visible", "Filter with `leaf__owner=request.user`.")],
    task=["Create a Checkup model that stores the sign, confidence and colour shares.", "Save every check automatically.", "Create a history page and a result page.", "Allow the owner to delete a result."],
    done=["Two checks appear in the history", "Another user cannot open your result"],
    extra="Show the change in green compared with the previous check of the same photo note.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("When do we need a ManyToManyField?", "When rows on both sides can have many links."),
          ("What happens to the results when a leaf photo is deleted?", "They are deleted too, because of CASCADE.")])
