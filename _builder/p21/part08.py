import kit
from text import k

def code(o):
    kit.add_form(k.ops(o), '''
    class Meta:
        model = Donor
        fields = ["name", "blood_group", "area", "phone", "last_donation",
                  "gap_days", "available", "consent"]
        widgets = {
            "last_donation": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "phone": forms.TextInput(attrs={"inputmode": "numeric"}),
        }
''', "Become a donor", "Blood donors")

LESSON = k.t(kit.lesson8(
    title="Forms: become a donor",
    goal="Let people register as a donor with a safe, checked form.",
    analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
    code=[("donors/forms.py", "class DonorForm", 9, "The form class", ["Only the listed `fields` appear.", "`type=\"date\"` gives a calendar.", "`inputmode` opens the number keys on a phone."]),
          ("donors/views.py", "def donor_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          ("donors/templates/donors/form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows all donor details", "Saving opens the new donor's page", "A missing blood group is not accepted"],
    task=["Create a ModelForm for Donor.", "Write a view that shows the form and saves it.", "Redirect to the new donor after saving.", "Show errors beside each field."],
    done=["A new donor appears in the list", "Refreshing the page does not add the donor twice"],
    extra="Add a placeholder such as 0000000001 to the phone field."))
