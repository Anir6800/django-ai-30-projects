from text import K

def code(o):
    o.append(K.F, '''
    def clean_minutes(self):
        minutes = self.cleaned_data["minutes"]
        if not 1 <= minutes <= 10:
            raise forms.ValidationError("Use 1 to 10 minutes, so it fits into a plan.")
        return minutes

    def clean_how_to(self):
        text = self.cleaned_data["how_to"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Explain it in at least 20 characters, so others can do it safely.")
        return text
''')
    o.replace(K.F, '"Explain it in at least 20 characters, so others can do it safely."', '"Please explain it in at least 20 characters."')
    K.views9(o)

LESSON = K.L9(
    goal="Complete the CRUD features and stop exercises that are too long or not explained.",
    code=[(K.F, "def clean_minutes", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "Python can check two limits at once: `1 <= minutes <= 10`.", "Always return the cleaned value."]),
          (K.V, "def exercise_update", 9, "Edit an existing exercise", ["`instance=exercise` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          (K.V, "def exercise_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean_minutes` and `clean_how_to` to `ExerciseForm`.", "Write the `exercise_update` and `exercise_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "An exercise with 60 minutes shows an error"],
    task=["Add an edit page for exercises.", "Add a delete page that asks for confirmation.", "Do not accept fewer than 1 or more than 10 minutes.", "Show a success message after each action."],
    done=["You can add, edit and delete an exercise", "60 minutes is refused with a clear message"],
    extra="Show a warning when an exercise has jumping but no sore area is ticked.")
