import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.owner(o, False, "Empty means a made-up sample area", "parking_areas",
              '<h2 class="h5 mb-1">{{ area.name }}</h2>', mine="My parking")
    o.replace("parking/views.py", "areas = ParkingArea.objects.all()", 'areas = ParkingArea.objects.select_related("owner")')
    o.replace("parking/admin.py", '"car_slots", "bike_slots"]', '"car_slots", "bike_slots", "owner"]')
    o.replace("parking/management/commands/seed_demo.py", "get_or_create(name=name, address=address, defaults={", "get_or_create(name=name, owner=None, defaults={")
    o.replace("parking/management/commands/seed_demo.py", '''                "lat": lat, "lng": lng, "price_per_hour": price,
''', '''                "address": address, "lat": lat, "lng": lng, "price_per_hour": price,
''')

LESSON = k.t(dict(
    title="Only the owner can change a parking area",
    goal="Connect every parking area to its owner. Everyone can see it, but only the owner can change it.",
    outcomes=["Add a ForeignKey", "Save the logged-in user as the owner", "Stop users from editing other people's data"],
    analogy="Think of shop boards in a market. Everybody can read every board, but only the shop owner can repaint it.",
    concepts=[("ForeignKey", "A link from one table to another. One user can own many parking areas."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Sample data", "Areas without an owner are samples. Nobody can edit them on the website.")],
    code=[("parking/models.py", "class ParkingArea(", 6, "The owner field", ["`null=True` allows sample areas without an owner.", "`CASCADE` removes the areas when the account is deleted."]),
          ("parking/views.py", "def area_create", 10, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("parking/views.py", "def area_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404 page."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/areas/",
    build=["Add the `owner` field to `ParkingArea`.", "Run `makemigrations` and `migrate`.", "Set the owner in `area_create`.", "Use `owner=request.user` in edit and delete.", "Show a My parking, Member or Sample badge."],
    expected=["Sample areas have a grey badge", "Your own area has a green badge and Edit/Delete buttons", "Another user can see your area but cannot edit it"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample areas have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each parking area.", "Allow only the owner to edit or delete.", "Show a badge for own and sample areas.", "Test with two different accounts."],
    done=["User B gets a 404 on user A's edit page", "A new area has the correct owner in the admin"],
    extra="Add a My parking page that shows only the user's own areas.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")]))
