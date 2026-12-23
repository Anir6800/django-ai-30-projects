from text import K

def code(o):
    o.append(K.F, '''
    def clean_summary(self):
        text = self.cleaned_data["summary"].strip()
        if len(text) < 40:
            raise forms.ValidationError("Please write at least 40 characters.")
        return text

    def clean_skills(self):
        skills = self.cleaned_data["skills"]
        if len(skills) > 8:
            raise forms.ValidationError("Choose 8 skills or fewer.")
        return skills
''')
    K.views9(o)

LESSON = K.L9(
    goal="Complete the CRUD features and check that every idea is clear and small enough to finish.",
    code=[(K.F, "def clean_summary", 11, "Your own rules", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
          (K.V, "def idea_update", 8, "Edit an existing idea", ["`instance=idea` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          (K.V, "def idea_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean_summary` and `clean_skills` to `IdeaForm`.", "Write the `idea_update` and `idea_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A short summary shows an error"],
    task=["Add an edit page for ideas.", "Add a delete page that asks for confirmation.", "Do not accept summaries under 40 characters or more than 8 skills.", "Show a success message after each action."],
    done=["You can add, edit and delete an idea", "A short summary is refused with a clear message"],
    extra="Do not allow an idea title that has only numbers.")
