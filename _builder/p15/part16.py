from kit import Kit, HOST
from text import K

def code(o):
    V = K.V
    o.append(K.F, '''

class FilterForm(BootstrapMixin, forms.Form):
    """All fields are optional, so an empty form shows the full journal."""
    q = forms.CharField(label="Word", max_length=60, required=False)
    mood = forms.TypedChoiceField(
        choices=[("", "All moods")] + Entry.MOODS, coerce=int, empty_value=None, required=False)
    start = forms.DateField(
        label="From", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    end = forms.DateField(
        label="To", required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def apply(self, entries):
        data = self.cleaned_data if self.is_valid() else {}
        if data.get("q"):
            entries = entries.filter(text__icontains=data["q"])
        if data.get("mood"):
            entries = entries.filter(mood=data["mood"])
        if data.get("start"):
            entries = entries.filter(date__gte=data["start"])
        if data.get("end"):
            entries = entries.filter(date__lte=data["end"])
        return entries
''')
    o.replace(V, "import EntryForm, PasswordForm, PinForm, ReflectForm, SignUpForm, UnlockForm\n", '''import (
    EntryForm, FilterForm, PasswordForm, PinForm, ReflectForm, SignUpForm, UnlockForm,
)
''')
    o.replace(V, "from django.http import JsonResponse\n", "from django.core.paginator import Paginator\nfrom django.http import JsonResponse\n")
    o.replace(V, '''    entries = Entry.objects.visible_to(request.user)
    return render(request, "journal/entry_list.html", {"entries": entries})
''', '''    form = FilterForm(request.GET)
    entries = form.apply(Entry.objects.visible_to(request.user))
    page = Paginator(entries, 5).get_page(request.GET.get("page"))
    return render(request, "journal/entry_list.html", {"page": page, "form": form})
''')
    K.pagination(o)
    L = K.T + "entry_list.html"
    o.replace(L, '''{% for entry in entries %}''', '''<form method="get" class="row g-2 mb-3 align-items-end">
  {% for field in form %}
  <div class="col-6 col-md">
    <label class="form-label small mb-1" for="{{ field.id_for_label }}">{{ field.label }}</label>
    {{ field }}{% for error in field.errors %}<div class="text-danger small">{{ error }}</div>{% endfor %}
  </div>
  {% endfor %}
  <div class="col-12 col-md-auto"><button class="btn btn-brand w-100" type="submit">Search</button></div>
</form>

{% for entry in page %}''')
    o.replace(L, '''<p>Nothing here yet. Write when you feel like it.</p>
{% endfor %}''', '''<p>No entries here. Write when you feel like it.</p>
{% endfor %}
{% include "journal/_pagination.html" %}''')

LESSON = K.L16(
    goal="Find old entries by word, mood and date, and show five entries on each page.",
    outcomes=["Use a form for GET filters", "Filter by a date range", "Split a long list into pages"],
    code=[(K.F, "def apply", 9, "One step for each filter", ["`is_valid()` also checks the dates.", "Empty fields change nothing."]),
          (K.V, "form = FilterForm", 4, "A short view", ["Filter first, then cut into pages.", "Only the user's own entries are searched."]),
          K.x(Kit.PAGE_NOTE)],
    open=f"{HOST}/entries/?q=friends",
    build=["Create `FilterForm` with word, mood, from and to.", "Write the `apply` method.", "Use `Paginator` with 5 entries per page.", "Create `_pagination.html`.", "Show the form above the journal."],
    expected=["Searching `friends` shows only entries with this word", "Page numbers appear when there are more than 5 entries", "The filters stay when you change the page"],
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("A wrong date shows an error page", "Check dates with a form, not with your own text code."),
              ("The list is empty after the change", "Loop over `page`, not `entries`.")],
    task=["Add a search box for a word.", "Add a filter for the mood.", "Add a date range with from and to.", "Show 5 entries on each page."],
    done=["Word, mood and dates work together", "Search and page number work together"],
    extra="Add a filter for one feeling, such as Calm.",
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data."),
          ("What does date__gte mean?", "The date is the same or later than the given day."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
