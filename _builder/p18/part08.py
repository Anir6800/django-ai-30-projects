from common import L8, add_form
from text import K


def code(o):
    o = K.ops(o)
    add_form(o, '''[
            "title", "genre", "moods", "language", "minutes", "year", "description",
        ]''', '''        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["moods"] = self.instance.mood_list()

    def clean_moods(self):
        return ", ".join(self.cleaned_data["moods"])
''')
    o.replace("movies/forms.py", "import Movie\n", "import MOODS, Movie\n")
    o.replace("movies/forms.py", '''class MovieForm(BootstrapMixin, forms.ModelForm):
''', '''class MovieForm(BootstrapMixin, forms.ModelForm):
    moods = forms.MultipleChoiceField(choices=MOODS, widget=forms.CheckboxSelectMultiple)

''')
    o.replace("@T@movie_list.html", "Add movie", "Add film")


LESSON = K.lesson(L8,
    analogy="To show a film in the hall, you fill a paper: title, language, length. The manager checks the paper. Only a complete paper goes on the list.",
    code=[("movies/forms.py", "class MovieForm", 9, "The form class", ["Only the listed `fields` appear.", "`moods` is changed from a text box to checkboxes."]), ("movies/forms.py", "def clean_moods", 2, "Many boxes become one text", ["The ticked boxes arrive as a list.", "We save them as `funny, relaxing` in one column."])] + L8["code"][1:2],
    build=["Create `movies/forms.py` with `MovieForm`.", "Show the moods as checkboxes and join them in `clean_moods`.", "Write the `movie_create` view.", "Add `movies/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add an Add film button on the list page."],
    expected=["The form shows seven fields, with checkboxes for moods", "Saving opens the new film's page", "A film without a title, mood or length is not accepted"],
    task=["Create a ModelForm for Movie.", "Write a view that shows the form and saves it.", "Redirect to the new film after saving.", "Show errors beside each field."],
    done=["A new film appears in the list", "Refreshing the page does not add the film twice"],
    extra="Show the message `Too long for one evening?` under the field when minutes is more than 180.")
