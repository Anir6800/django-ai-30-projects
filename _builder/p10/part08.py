from common import L8, add_form
from text import K


def code(o):
    o = K.ops(o)
    add_form(o, '["title", "author", "genre", "moods", "year", "description"]', '''        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["moods"] = self.instance.mood_list()

    def clean_moods(self):
        return ", ".join(self.cleaned_data["moods"])
''')
    o.replace("books/forms.py", "import Book\n", "import MOODS, Book\n")
    o.replace("books/forms.py", '''class BookForm(BootstrapMixin, forms.ModelForm):
''', '''class BookForm(BootstrapMixin, forms.ModelForm):
    moods = forms.MultipleChoiceField(choices=MOODS, widget=forms.CheckboxSelectMultiple)

''')


LESSON = K.lesson(L8,
    analogy="When you give a book to the library, you fill a small slip with title, author and type. The librarian checks the slip and only then puts the book on the shelf.",
    code=[("books/forms.py", "class BookForm", 7, "The form class", ["Only the listed `fields` appear.", "`moods` is changed from a text box to checkboxes."]), ("books/forms.py", "def clean_moods", 2, "Many boxes become one text", ["The ticked boxes arrive as a list.", "We save them as `warm, funny` in one column."])] + L8["code"][1:2],
    build=["Create `books/forms.py` with `BookForm`.", "Show the moods as checkboxes and join them in `clean_moods`.", "Write the `book_create` view.", "Add `books/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add an Add book button on the list page."],
    expected=["The form shows six fields, with checkboxes for moods", "Saving opens the new book's page", "A book without a title or mood is not accepted"],
    extra="Do not allow a year in the future.")
