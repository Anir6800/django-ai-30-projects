from common import *

code, LESSON = part11(
    seed_pairs=[("get_or_create(note=note, date=date, defaults=values)", "get_or_create(note=note, date=date, owner=None, defaults=values)")],
    heading='''        <h2 class="h5 mb-1">{{ expense.note }}</h2>
''', order_field="date", logged_in="self.filter(owner=user)", doc="Users see only their own expenses. Guests see the samples.",
    code=[(M, "class <<Q>>", 6, "One rule, used everywhere", ["A user sees only rows with their own name.", "Guests see the samples, which have no owner.", "Every page uses this same rule."]),
          (V, "def <<e>>_create", 8, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          (V, "def <<e>>_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the <<eh>> exists."])],
    expected=["A guest sees 8 samples with a grey badge", "A new user sees an empty list, because it is their own notebook", "Another user cannot open your expense"],
    task=["Add an owner to each expense.", "Show users only their own expenses. Show samples only to guests.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's expense", "A guest cannot edit a sample"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample expenses have no owner."),
              ("The list is empty after login", "This is correct. Add your first expense. Tomorrow you will import many at once."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too.")],
    extra="Show the total of all visible expenses above the list.")
