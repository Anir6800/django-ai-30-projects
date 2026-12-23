import kit
from text import k

def code(o):
    kit.edit_and_delete(k.ops(o), '''
    def clean(self):
        data = super().clean()
        opens, closes = data.get("opens"), data.get("closes")
        if opens and closes and closes <= opens:
            self.add_error("closes", "Closing time must be after opening time.")
        if data.get("lat") is not None and not -90 <= data["lat"] <= 90:
            self.add_error("lat", "Latitude must be between -90 and 90.")
        if data.get("lng") is not None and not -180 <= data["lng"] <= 180:
            self.add_error("lng", "Longitude must be between -180 and 180.")
        return data
''', "Place")

LESSON = k.t(kit.lesson9(
    goal="Complete the CRUD features and check that opening hours and positions make sense.",
    analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
    code=[("travel/forms.py", "def clean", 10, "Your own rules", ["`clean` can compare two fields with each other.", "`add_error` shows the text under the right field.", "Always return the cleaned data."]),
          ("travel/views.py", "def place_update", 8, "Edit an existing place", ["`instance=place` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          ("travel/views.py", "def place_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    build=["Add `clean` to `PlaceForm`.", "Write the `place_update` and `place_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "Closing before opening shows an error"],
    mistakes=[("Editing creates a second place", "Pass `instance=place` to the form."),
              ("`KeyError: 'opens'`", "Use `data.get(\"opens\")`. A wrong field is missing from the dictionary."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    task=["Add an edit page for places.", "Add a delete page that asks for confirmation.", "Do not accept a closing time before the opening time.", "Show a success message after each action."],
    done=["You can add, edit and delete a place", "Wrong timings are refused with a clear message"],
    extra="Do not allow a visit time longer than 8 hours."))
