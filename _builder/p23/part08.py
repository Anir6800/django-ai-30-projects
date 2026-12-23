import kit
from text import k

def code(o):
    kit.add_form(k.ops(o), '''
    class Meta:
        model = Provider
        fields = ["name", "category", "area", "rate", "experience", "about", "phone"]
        widgets = {
            "about": forms.Textarea(attrs={"rows": 3}),
            "phone": forms.TextInput(attrs={"inputmode": "numeric"}),
        }
''', "Offer a service", "Service providers")

LESSON = k.t(kit.lesson8(
    title="Forms: offer a service",
    goal="Let people offer their own service with a safe, checked form.",
    analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
    code=[("services_app/forms.py", "class ProviderForm", 8, "The form class", ["Only the listed `fields` appear.", "`rows` sets the height of the text box.", "`inputmode` opens the number keys on a phone."]),
          ("services_app/views.py", "def provider_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          ("services_app/templates/services_app/form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows all provider details", "Saving opens the new provider's page", "A missing category is not accepted"],
    task=["Create a ModelForm for Provider.", "Write a view that shows the form and saves it.", "Redirect to the new provider after saving.", "Show errors beside each field."],
    done=["A new provider appears in the list", "Refreshing the page does not add the provider twice"],
    extra="Add a placeholder text to the about field."))
