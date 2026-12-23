import kit
from text import k

def code(o):
    o = k.ops(o)
    o.replace("donors/forms.py", "from django import forms\n", "from django import forms\nfrom django.utils import timezone\n")
    kit.edit_and_delete(o, '''
    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "")
        if len(phone) != 10 or not phone.isdigit():
            raise forms.ValidationError("Please write a 10-digit phone number.")
        return phone

    def clean_last_donation(self):
        day = self.cleaned_data["last_donation"]
        if day and day > timezone.localdate():
            raise forms.ValidationError("This date is in the future.")
        return day

    def clean_consent(self):
        if not self.cleaned_data["consent"]:
            raise forms.ValidationError("We can list you only with your permission.")
        return True
''', "Donor")

LESSON = k.t(kit.lesson9(
    goal="Complete the CRUD features and check phone number, date and permission.",
    analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
    concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
              ("Validation", "Checking data before it is saved."),
              ("Consent", "The person clearly says yes before we show their data.")],
    code=[("donors/forms.py", "def clean_phone", 5, "Check the phone number", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
          ("donors/forms.py", "def clean_consent", 4, "Ask for permission", ["No tick means no listing.", "The user can delete the profile at any time."]),
          ("donors/views.py", "def donor_update", 9, "Edit an existing donor", ["`instance=donor` fills the form with old data.", "`save()` changes that row and does not add a new one."])],
    build=["Add the three `clean_` methods to `DonorForm`.", "Write the `donor_update` and `donor_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A 5-digit phone number shows an error"],
    mistakes=[("Editing creates a second donor", "Pass `instance=donor` to the form."),
              ("Field becomes empty after saving", "Your `clean_` method must return the value."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    task=["Add an edit page for donors.", "Add a delete page that asks for confirmation.", "Check the phone number, the date and the permission box.", "Show a success message after each action."],
    done=["You can add, edit and delete a donor", "A future donation date is refused"],
    extra="Do not allow a name that has numbers in it."))
