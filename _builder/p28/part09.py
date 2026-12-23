import kit
from text import k

def code(o):
    kit.edit_and_delete(k.ops(o), '''
    def clean_price_per_hour(self):
        price = self.cleaned_data["price_per_hour"]
        if price > 500:
            raise forms.ValidationError("The price can be at most Rs 500 per hour.")
        return price

    def clean(self):
        data = super().clean()
        cars, bikes = data.get("car_slots"), data.get("bike_slots")
        if cars is None or bikes is None:
            return data
        if not 1 <= cars + bikes <= 200:
            raise forms.ValidationError("An area needs 1 to 200 slots.")
        if cars < self.old_cars or bikes < self.old_bikes:
            raise forms.ValidationError("You can add slots, but you cannot remove them.")
        return data
''', "Parking area", after_save="        area.make_slots()\n")
    k.ops(o).replace("parking/forms.py", '''"car_slots", "bike_slots"]

''', '''"car_slots", "bike_slots"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remember the old numbers, because a slot may already be booked by someone.
        saved = self.instance.pk
        self.old_cars = self.instance.car_slots if saved else 0
        self.old_bikes = self.instance.bike_slots if saved else 0

''')

LESSON = k.t(kit.lesson9(
    goal="Complete the CRUD features and check the price and the number of slots.",
    analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
    code=[("parking/forms.py", "    def clean(self)", 10, "A rule for two fields", ["`clean` can compare several fields.", "`data.get` is safe when one field has an error.", "Slots can be added but not removed."]),
          ("parking/views.py", "def area_update", 10, "Edit an existing area", ["`instance=area` fills the form with old data.", "`make_slots` adds only the new slots."]),
          ("parking/views.py", "def area_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean_price_per_hour` and `clean` to `AreaForm`.", "Write the `area_update` and `area_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A smaller number of slots shows an error"],
    mistakes=[("Editing creates a second area", "Pass `instance=area` to the form."),
              ("`'>' not supported between 'NoneType' and 'int'`", "A field had an error. Check for `None` before you compare."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    task=["Add an edit page for parking areas.", "Add a delete page that asks for confirmation.", "Check the price and the number of slots.", "Show a success message after each action."],
    done=["You can add, edit and delete a parking area", "Changing 6 car slots to 5 is refused with a clear message"],
    extra="Check that latitude is between -90 and 90."))
