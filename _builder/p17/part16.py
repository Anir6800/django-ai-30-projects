from kit import Kit, HOST
from text import K

def code(o):
    V, F, L = K.V, K.F, K.T + "exercise_list.html"
    o.replace(F, "\n\nfrom .models", "\nfrom django.db.models import Q\n\nfrom .models")
    o.append(F, '''

class FilterForm(BootstrapMixin, forms.Form):
    """All fields are optional, so an empty form shows every exercise."""
    q = forms.CharField(label="Search", max_length=60, required=False)
    muscle = forms.ChoiceField(
        label="Area", choices=[("", "All areas")] + Exercise.MUSCLES, required=False)
    equipment = forms.ChoiceField(
        choices=[("", "Any equipment")] + Exercise.EQUIPMENT, required=False)
    sore = forms.ChoiceField(
        label="Good for a sore", choices=[("", "Nothing sore")] + Exercise.LIMITS, required=False)

    def apply(self, exercises):
        data = self.cleaned_data if self.is_valid() else {}
        if data.get("q"):
            exercises = exercises.filter(
                Q(name__icontains=data["q"]) | Q(how_to__icontains=data["q"]))
        for field in ["muscle", "equipment"]:
            if data.get(field):
                exercises = exercises.filter(**{field: data[field]})
        if data.get("sore"):
            exercises = [e for e in exercises if data["sore"] not in e.avoid_for]
        return exercises
''')
    o.replace(F, '"Good for a sore"', '"Leave out for a sore"')
    o.replace(V, "import ExerciseForm, LogForm", "import ExerciseForm, FilterForm, LogForm")
    text = (o.root / V).read_text()
    line = next(l for l in text.splitlines() if l.startswith("from django.shortcuts"))
    o.replace(V, line + "\n", "from django.core.paginator import Paginator\n" + line + "\n")
    o.replace(V, '''    exercises = Exercise.objects.visible_to(request.user)
    return render(request, "fitness/exercise_list.html", {"exercises": exercises})
''', '''    form = FilterForm(request.GET)
    exercises = form.apply(Exercise.objects.visible_to(request.user))
    page = Paginator(exercises, 6).get_page(request.GET.get("page"))
    return render(request, "fitness/exercise_list.html", {"page": page, "form": form})
''')
    K.pagination(o)
    o.replace(L, '''<div class="row g-3">
  {% for exercise in exercises %}''', '''<form method="get" class="row g-2 mb-3 align-items-end">
  {% for field in form %}
  <div class="col-6 col-md">
    <label class="form-label small mb-1" for="{{ field.id_for_label }}">{{ field.label }}</label>
    {{ field }}
  </div>
  {% endfor %}
  <div class="col-12 col-md-auto"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

<div class="row g-3">
  {% for exercise in page %}''')
    o.replace(L, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "fitness/_pagination.html" %}
{% endblock %}''')

LESSON = K.L16(
    goal="Find exercises by word, area, equipment and sore area, and show six on each page.",
    outcomes=["Use a form for GET filters", "Filter a JSON list with Python", "Split a long list into pages"],
    code=[(K.F, "def apply", 12, "One step for each filter", ["`**{field: value}` builds the filter from the field name.", "The sore area is checked in Python, because it is a JSON list."]),
          (K.V, "form = FilterForm", 4, "A short view", ["Filter first, then cut into pages.", "Only samples and own exercises are searched."]),
          K.x(Kit.PAGE_NOTE)],
    open=f"{HOST}/exercises/?q=wall",
    build=["Create `FilterForm` with four optional fields.", "Write the `apply` method.", "Use `Paginator` with 6 exercises per page.", "Create `_pagination.html`.", "Show the form above the cards."],
    expected=["Searching `wall` shows only exercises with this word", "Choosing a sore knee hides knee exercises", "The filters stay when you change the page"],
    task=["Search in the name and in the explanation.", "Add filters for area and equipment.", "Add a filter that leaves out exercises for a sore area.", "Show 6 exercises on each page."],
    done=["All filters work together", "Search and page number work together"],
    extra="Add a checkbox that shows only low-impact exercises.")
