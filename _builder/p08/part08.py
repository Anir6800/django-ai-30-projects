import kit
from text import k

def code(o):
    kit.add_form(k.ops(o), '''
    class Meta:
        model = Place
        fields = ["name", "city", "interest", "lat", "lng", "ticket",
                  "visit_minutes", "opens", "closes", "about"]
        widgets = {
            "opens": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "closes": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "about": forms.Textarea(attrs={"rows": 3}),
        }
''', "Add a place", "Places to visit")

LESSON = k.t(kit.lesson8(
    title="Forms: add a place",
    goal="Let visitors add a place with a safe, checked form.",
    analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
    code=[("travel/forms.py", "class PlaceForm", 11, "The form class", ["Only the listed `fields` appear.", "`type=\"time\"` gives a clock in the browser.", "`rows` sets the height of the text box."]),
          ("travel/views.py", "def place_create", 6, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          ("travel/templates/travel/form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows all the details of a place", "Saving opens the new place's page", "Letters in the latitude box are not accepted"],
    task=["Create a ModelForm for Place.", "Write a view that shows the form and saves it.", "Redirect to the new place after saving.", "Show errors beside each field."],
    done=["A new place appears in the list", "Refreshing the page does not add the place twice"],
    extra="Add a placeholder text to the name field."))
