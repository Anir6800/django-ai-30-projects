import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.owner(o, True, "Empty means a sample pet that everyone can see", "pets",
              '<h2 class="h5 mb-1">{{ pet.name }}</h2>', mine="My pet")
    o.replace("pets/admin.py", '"age", "weight"]', '"age", "weight", "owner"]')
    o.replace("pets/management/commands/seed_demo.py", "name=name, species=species, defaults", "name=name, species=species, owner=None, defaults")

LESSON = k.t(dict(
    title="Private data for each user",
    goal="Connect every pet to its owner, so users can see and change only their own pets.",
    outcomes=["Add a ForeignKey", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
    concepts=[("ForeignKey", "A link from one table to another. One user can have many pets."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("pets/models.py", "class PetQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample pets.", "Every page uses this same rule."]),
          ("pets/views.py", "def pet_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("pets/views.py", "def pet_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the pet exists."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/pets/",
    build=["Add the `owner` field to `Pet`.", "Add `PetQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `pet_create`.", "Use `owner=request.user` in edit and delete.", "Show a My pet or Sample badge."],
    expected=["Sample pets have a grey badge", "Your own pet has a green badge and Edit/Delete buttons", "Another user cannot open your pet"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample pets have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each pet.", "Show users only sample pets and their own pets.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's pet", "Sample pets cannot be edited by normal users"],
    extra="Let two family members share one pet.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")]))
