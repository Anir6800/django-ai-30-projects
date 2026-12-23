import kit
from text import k

def code(o):
    kit.edit_and_delete(k.ops(o), '''
    def clean_birth_date(self):
        birth_date = self.cleaned_data["birth_date"]
        today = timezone.localdate()
        if birth_date > today:
            raise forms.ValidationError("The birthday cannot be in the future.")
        if birth_date.year < today.year - 60:
            raise forms.ValidationError("Please check the year.")
        return birth_date

    def clean_weight(self):
        weight = self.cleaned_data["weight"]
        if not 0 < weight <= 120:
            raise forms.ValidationError("The weight must be more than 0 and at most 120 kg.")
        return weight
''', "Pet")
    k.ops(o).replace("pets/forms.py", "from django import forms\n", "from django import forms\nfrom django.utils import timezone\n")

LESSON = k.t(kit.lesson9(
    goal="Complete the CRUD features and check the birthday and the weight.",
    analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
    code=[("pets/forms.py", "def clean_birth_date", 8, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
          ("pets/views.py", "def pet_update", 9, "Edit an existing pet", ["`instance=pet` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          ("pets/views.py", "def pet_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean_birth_date` and `clean_weight` to `PetForm`.", "Write the `pet_update` and `pet_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A birthday in the future shows an error"],
    mistakes=[("Editing creates a second pet", "Pass `instance=pet` to the form."),
              ("Field becomes empty after saving", "Your `clean_` method must return the value."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    task=["Add an edit page for pets.", "Add a delete page that asks for confirmation.", "Check the birthday and the weight.", "Show a success message after each action."],
    done=["You can add, edit and delete a pet", "A weight of 500 kg is refused with a clear message"],
    extra="Show a warning when the new weight is very different from the old one."))
