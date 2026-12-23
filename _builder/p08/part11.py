import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.owner(o, True, "Empty means a sample place that everyone can see", "places",
              '<h2 class="h5 mb-1">{{ place.name }}</h2>', mine="My place")
    o.replace("travel/admin.py", '"ticket", "visit_minutes"', '"ticket", "owner"')
    o.replace("travel/management/commands/seed_demo.py", "name=name, city=city, defaults", "name=name, city=city, owner=None, defaults")

LESSON = k.t(dict(
    title="Private data for each user",
    goal="Connect every place to its owner, so users can see and change only their own places.",
    outcomes=["Add a ForeignKey", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
    concepts=[("ForeignKey", "A link from one table to another. One user can have many places."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("travel/models.py", "class PlaceQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample places.", "Every page uses this same rule."]),
          ("travel/views.py", "def place_create", 8, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("travel/views.py", "def place_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the place exists."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/places/",
    build=["Add the `owner` field to `Place`.", "Add `PlaceQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `place_create`.", "Use `owner=request.user` in edit and delete.", "Show a My place or Sample badge."],
    expected=["Sample places have a grey badge", "Your own place has a green badge and Edit/Delete buttons", "Another user cannot open your place"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample places have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each place.", "Show users only sample places and their own places.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's place", "Sample places cannot be edited by normal users"],
    extra="Add a My places page that shows only the user's own places.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")]))
