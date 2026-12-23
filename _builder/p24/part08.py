import kit
from text import k

def code(o):
    kit.add_form(k.ops(o), '''
    class Meta:
        model = Pet
        fields = ["name", "species", "breed", "birth_date", "weight", "notes"]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
''', "Add a pet", "Pets")

LESSON = k.t(kit.lesson8(
    title="Forms: add a pet",
    goal="Let people add a pet with a safe, checked form.",
    analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
    code=[("pets/forms.py", "class PetForm", 8, "The form class", ["Only the listed `fields` appear.", "`type: date` shows a calendar in the browser.", "`rows` sets the height of the text box."]),
          ("pets/views.py", "def pet_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          ("pets/templates/pets/form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows six fields and a calendar", "Saving opens the new pet's page", "A pet without a name is not accepted"],
    task=["Create a ModelForm for Pet.", "Write a view that shows the form and saves it.", "Redirect to the new pet after saving.", "Show errors beside each field."],
    done=["A new pet appears in the list", "Refreshing the page does not add the pet twice"],
    extra="Add a placeholder text to the notes field."))
