import kit
from text import k

def code(o):
    kit.add_form(k.ops(o), '''
    class Meta:
        model = ParkingArea
        fields = ["name", "address", "lat", "lng", "price_per_hour",
                  "car_slots", "bike_slots"]
''', "Add a parking area", "Parking areas", after_save="        area.make_slots()\n")

LESSON = k.t(kit.lesson8(
    title="Forms: add a parking area",
    goal="Let people add a parking area with a safe, checked form.",
    analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
    code=[("parking/forms.py", "class AreaForm", 5, "The form class", ["Only the listed `fields` appear.", "Django chooses number boxes for number fields."]),
          ("parking/views.py", "def area_create", 8, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "After saving, `make_slots` adds the slots."]),
          ("parking/templates/parking/form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    expected=["The form shows seven fields", "Saving opens the new area with all its slots", "An empty name is not accepted"],
    task=["Create a ModelForm for ParkingArea.", "Write a view that shows the form and saves it.", "Make the slots after saving.", "Show errors beside each field."],
    done=["A new parking area appears in the list with its slots", "Refreshing the page does not add the area twice"],
    extra="Add help text that explains where to find latitude and longitude."))
