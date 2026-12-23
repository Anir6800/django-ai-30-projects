from text import K

def code(o):
    K.form8(o, '''
model = Exercise
fields = ["name", "muscle", "level", "equipment", "minutes", "low_impact", "avoid_for", "how_to"]
widgets = {"how_to": forms.Textarea(attrs={"rows": 3})}
''')
    o.replace(K.F, '''        fields = ["name", "muscle", "level", "equipment", "minutes", "low_impact", "avoid_for", "how_to"]
''', '''        fields = [
            "name", "muscle", "level", "equipment",
            "minutes", "low_impact", "avoid_for", "how_to",
        ]
''')
    o.replace(K.F, '''class ExerciseForm(BootstrapMixin, forms.ModelForm):
''', '''class ExerciseForm(BootstrapMixin, forms.ModelForm):
    avoid_for = forms.MultipleChoiceField(
        label="Leave out when this is sore", choices=Exercise.LIMITS, required=False,
        widget=forms.CheckboxSelectMultiple)

''')

LESSON = K.L8(
    title="Forms: add an exercise",
    code=[(K.F, "class ExerciseForm", 12, "The form class", ["`avoid_for` becomes a group of checkboxes.", "Only the listed `fields` appear."]),
          (K.V, "def exercise_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          (K.T + "form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows muscle, level, equipment and sore areas", "Saving opens the new exercise's page", "An empty name shows an error beside the field"])
