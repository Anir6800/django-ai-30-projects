from common import C9, L9, Q9, edit_delete
from text import K


def code(o):
    o = K.ops(o)
    edit_delete(o, '''
    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 30:
            raise forms.ValidationError("Please describe the film in at least 30 characters.")
        return text
''')
    o.replace("movies/views.py", '"heading": "Edit movie"', '"heading": "Edit film"')


LESSON = K.lesson(L9,
    goal="Complete the CRUD features and check that every film has a useful description.",
    analogy="A cinema manager adds a film, corrects a wrong start time, and removes the film when its last show is over. Before she removes a poster, she checks the name once more.",
    code=[("movies/forms.py", "def clean_description", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
          (C9[0][0], C9[0][1], 8, "Edit an existing film", C9[0][4]), C9[1]],
    build=["Add `clean_description` to `MovieForm`.", "Write the `movie_update` and `movie_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form with the right moods ticked", "A green message appears after each change", "A short description shows an error"],
    mistakes=[("Editing creates a second film", "Pass `instance=movie` to the form."),
              ("Field becomes empty after saving", "Your `clean_` method must return the value."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    task=["Add an edit page for films.", "Add a delete page that asks for confirmation.", "Do not accept descriptions under 30 characters.", "Show a success message after each action."],
    done=["You can add, edit and delete a film", "A short description is refused with a clear message"],
    extra="Do not allow two films with the same title and year.", quiz=Q9)
