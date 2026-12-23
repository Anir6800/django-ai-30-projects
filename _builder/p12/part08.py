from text import K

def code(o):
    K.form8(o, '''
model = ProjectIdea
fields = ["title", "topic", "summary", "skills"]
widgets = {
    "summary": forms.Textarea(attrs={"rows": 4}),
    "skills": forms.CheckboxSelectMultiple(),
}
''')

LESSON = K.L8(
    title="Forms: add an idea",
    goal="Let visitors add a project idea and tick the skills it needs.",
    code=[(K.F, "class IdeaForm", 8, "The form class", ["Only the listed `fields` appear.", "`CheckboxSelectMultiple` shows one checkbox for each skill."]),
          (K.V, "def idea_create", 6, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          (K.T + "form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows Title, Topic, Summary and skill checkboxes", "Saving opens the new idea's page", "An idea without a title or skill is not accepted"])
