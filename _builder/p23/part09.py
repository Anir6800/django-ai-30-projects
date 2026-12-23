import kit
from text import k

def code(o):
    kit.edit_and_delete(k.ops(o), '''
    def clean_phone(self):
        phone = self.cleaned_data["phone"].replace(" ", "")
        if len(phone) != 10 or not phone.isdigit():
            raise forms.ValidationError("Please write a 10-digit phone number.")
        return phone

    def clean_rate(self):
        rate = self.cleaned_data["rate"]
        if not 50 <= rate <= 5000:
            raise forms.ValidationError("The price must be between Rs 50 and Rs 5000.")
        return rate
''', "Provider")

LESSON = k.t(kit.lesson9(
    goal="Complete the CRUD features and check the phone number and the price.",
    analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
    code=[("services_app/forms.py", "def clean_phone", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
          ("services_app/views.py", "def provider_update", 9, "Edit an existing provider", ["`instance=provider` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          ("services_app/views.py", "def provider_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean_phone` and `clean_rate` to `ProviderForm`.", "Write the `provider_update` and `provider_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A price of Rs 5 shows an error"],
    mistakes=[("Editing creates a second provider", "Pass `instance=provider` to the form."),
              ("Field becomes empty after saving", "Your `clean_` method must return the value."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    task=["Add an edit page for providers.", "Add a delete page that asks for confirmation.", "Check the phone number and the price.", "Show a success message after each action."],
    done=["You can add, edit and delete a provider", "A 5-digit phone number is refused with a clear message"],
    extra="Do not allow more than 60 years of experience."))
