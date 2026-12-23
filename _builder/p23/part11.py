import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.owner(o, False, "Empty means a made-up sample provider", "providers",
              '<h2 class="h5 mb-1">{{ provider.name }}</h2>', mine="My service")
    o.replace("services_app/views.py", "providers = Provider.objects.all()", 'providers = Provider.objects.select_related("area", "owner")')
    o.replace("services_app/admin.py", '"rate", "experience"]', '"rate", "owner"]')
    o.replace("services_app/management/commands/seed_demo.py", "name=name, category=category, defaults", "name=name, category=category, owner=None, defaults")
    o.replace("@T@provider_detail.html", "<li>Phone: shown after an accepted booking</li>", '''<li>
        Phone:
        {% if provider.owner == user %}{{ provider.phone }} (only you can see this)
        {% else %}shown after an accepted booking{% endif %}
      </li>''')

LESSON = k.t(dict(
    title="Only the owner can change a service",
    goal="Connect every provider to its owner. Everyone can read it, but only the owner can change it.",
    outcomes=["Add a ForeignKey", "Save the logged-in user as the owner", "Stop users from editing other people's data"],
    analogy="Think of shop boards in a market. Everybody can read every board, but only the shop owner can repaint it.",
    concepts=[("ForeignKey", "A link from one table to another. One user can offer many services."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Public and private", "Service and price are public. The phone number is private.")],
    code=[("services_app/models.py", "class Provider(", 6, "The owner field", ["`null=True` allows sample providers without an owner.", "`CASCADE` removes the services when the account is deleted."]),
          ("services_app/views.py", "def provider_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("services_app/views.py", "def provider_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404 page."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/providers/",
    build=["Add the `owner` field to `Provider`.", "Run `makemigrations` and `migrate`.", "Set the owner in `provider_create`.", "Use `owner=request.user` in edit and delete.", "Show a My service, Member or Sample badge.", "Show the phone only to the owner."],
    expected=["Sample providers have a grey badge", "Your own service has a green badge and Edit/Delete buttons", "Another user can read your service but cannot edit it"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample providers have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each provider.", "Allow only the owner to edit or delete.", "Show the phone number only to the owner.", "Test with two different accounts."],
    done=["User B gets a 404 on user A's edit page", "User B cannot see user A's phone number"],
    extra="Add a My services page that shows only the user's own services.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")]))
