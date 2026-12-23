from text import K

def code(o):
    K.form8(o, '''
model = Entry
fields = ["date", "mood", "feelings", "text"]
widgets = {
    "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    "text": forms.Textarea(attrs={"rows": 6}),
}
labels = {"text": "What is on your mind?"}
''')
    o.replace(K.F, '''class EntryForm(BootstrapMixin, forms.ModelForm):
''', '''class EntryForm(BootstrapMixin, forms.ModelForm):
    mood = forms.TypedChoiceField(
        label="How are you?", choices=Entry.MOODS, coerce=int, widget=forms.RadioSelect)
    feelings = forms.MultipleChoiceField(
        choices=Entry.FEELINGS, required=False, widget=forms.CheckboxSelectMultiple)

''')
    o.replace(K.V, "def entry_list(request):", '''def help_page(request):
    return render(request, "journal/help.html")


def entry_list(request):''')
    K.url(o, "about", '    path("help/", views.help_page, name="help"),\n')
    K.page(o, "help.html", "Help", '''
<h1 class="h3">Talk to someone</h1>
<p>You do not need a special reason to call. You can call for yourself or for a friend.</p>
{% include "journal/_contacts.html" %}
<p class="mt-3">You can also talk to a person you trust: a friend, someone in your family,
  a teacher or your college counsellor.</p>
<p class="text-secondary">This journal is a student project. It is not medical care and it cannot
  tell you if you have an illness. A doctor or counsellor can help you with that.</p>''')
    o.write(K.T + "_contacts.html", '''
<ul class="list-group">
  <li class="list-group-item"><strong>Tele-MANAS: <a href="tel:14416">14416</a></strong>
    or <a href="tel:18008914416">1800 891 4416</a>.
    Free mental health support by phone in many Indian languages, day and night.</li>
  <li class="list-group-item"><strong>Emergency: <a href="tel:112">112</a></strong>.
    Call now if you or someone near you is in danger.</li>
</ul>
''')
    o.replace(K.T + "base.html", '''    <a href="tel:112">112</a>.
''', '''    <a href="tel:112">112</a>. <a href="{% url 'help' %}">More about help</a>
''')

LESSON = K.L8(
    title="Forms: write an entry",
    goal="Add a check-in form for mood, feelings and text, and a help page that is easy to find.",
    outcomes=["Create a ModelForm", "Use radio buttons and checkboxes", "Protect a form with a CSRF token"],
    code=[(K.F, "class EntryForm", 13, "The check-in form", ["`RadioSelect` shows all five moods at once.", "Feelings are optional: `required=False`."]),
          (K.V, "def entry_create", 7, "Show, check, save", ["First visit: an empty form with today's date.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          (K.T + "form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    build=["Create `journal/forms.py` with `EntryForm`.", "Write the `entry_create` view.", "Add `entries/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add a button on the journal page.", "Create the help page and link it in the footer."],
    expected=["The form shows the date, five moods, feelings and a text box", "Saving opens the new entry", "`/help/` shows Tele-MANAS 14416 and 112"],
    task=["Create a ModelForm for Entry.", "Show the moods as radio buttons and the feelings as checkboxes.", "Redirect to the new entry after saving.", "Create a help page and link it on every page."],
    extra="Add a gentle placeholder, for example: You can write one line or a full page.")
