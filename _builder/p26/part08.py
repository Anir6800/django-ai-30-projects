from text import K

def code(o):
    K.form8(o, '''
model = Skill
fields = ["name", "category", "description", "first_session"]
widgets = {"description": forms.Textarea(attrs={"rows": 4})}
''')

LESSON = K.L8(
    goal="Let visitors add a new skill with a safe, checked form.",
    code=[(K.F, "class SkillForm", 5, "The form class", ["Only the listed `fields` appear.", "`widgets` changes how a field looks."]),
          (K.V, "def skill_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          (K.T + "form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows Name, Category, Description and First session", "Saving opens the new skill's page", "A name that already exists is not accepted"])
