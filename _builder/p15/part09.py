from text import K

def code(o):
    o.replace(K.F, "from django import forms\n", "from django import forms\nfrom django.utils import timezone\n")
    o.append(K.F, '''
    def clean_date(self):
        date = self.cleaned_data["date"]
        if date > timezone.localdate():
            raise forms.ValidationError("This day is in the future. Choose an earlier day.")
        return date
''')
    K.views9(o)

LESSON = K.L9(
    goal="Complete the CRUD features and stop dates that are in the future.",
    code=[(K.F, "def clean_date", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
          (K.V, "def entry_update", 9, "Edit an existing entry", ["`instance=entry` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          (K.V, "def entry_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean_date` to `EntryForm`.", "Write the `entry_update` and `entry_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "Tomorrow's date shows an error"],
    task=["Add an edit page for entries.", "Add a delete page that asks for confirmation.", "Do not accept a date in the future.", "Show a short message after each action."],
    done=["You can add, edit and delete an entry", "A future date is refused with a clear message"],
    extra="Do not accept dates that are more than 5 years old.")
