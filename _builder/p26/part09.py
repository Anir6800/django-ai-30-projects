from text import K

def code(o):
    o.append(K.F, '''
    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        same = Skill.objects.filter(name__iexact=name).exclude(pk=self.instance.pk)
        if same.exists():
            raise forms.ValidationError("This skill is already in the list.")
        return name

    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 20:
            raise forms.ValidationError("Please write at least 20 characters.")
        return text
''')
    K.views9(o)

LESSON = K.L9(
    goal="Complete the CRUD features and stop double names and very short descriptions.",
    code=[(K.F, "def clean_name", 6, "Your own rule", ["The name must be `clean_` plus the field name.", "`iexact` ignores capital letters, so `guitar` equals `Guitar`.", "Always return the cleaned value."]),
          (K.V, "def skill_update", 9, "Edit an existing skill", ["`instance=skill` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          (K.V, "def skill_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean_name` and `clean_description` to `SkillForm`.", "Write the `skill_update` and `skill_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "Adding `guitar` shows an error, because Guitar exists"],
    task=["Add an edit page for skills.", "Add a delete page that asks for confirmation.", "Do not accept a name that already exists in capital or small letters.", "Show a success message after each action."],
    done=["You can add, edit and delete a skill", "Adding guitar again is refused with a clear message"],
    extra="Do not allow a skill name that has only numbers.")
