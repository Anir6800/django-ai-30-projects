from common import lesson

T = "lostfound/templates/lostfound/"

def code(o):
    M, V = "lostfound/models.py", "lostfound/views.py"
    o.replace(M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\n")
    o.replace(M, '''class Item(models.Model):
''', '''class Item(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="items",
        help_text="Empty means a sample item",
    )
''')
    o.replace(M, '''    description = models.TextField()
''', '''    description = models.TextField()
    contact = models.CharField(
        max_length=100, blank=True,
        help_text="Phone or email. Other users cannot see this.",
    )
''')
    o.append(M, '''
    def contact_visible_to(self, user):
        return self.owner_id is not None and self.owner_id == user.id
''')
    o.run("manage.py", "makemigrations", "lostfound", "-n", "item_owner_contact")
    o.replace("lostfound/forms.py", '"date", "description"]', '"date", "description", "contact"]')
    for v in ("update", "delete"):
        o.replace(V, f'''def item_{v}(request, pk):
    item = get_object_or_404(Item, pk=pk)''', f'''def item_{v}(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)''')
    o.replace(V, '''        item = form.save()
''', '''        item = form.save(commit=False)
        item.owner = request.user
        item.save()
''')
    o.replace(V, '''    return render(request, "lostfound/item_detail.html", {"item": item})
''', '''    context = {"item": item, "show_contact": item.contact_visible_to(request.user)}
    return render(request, "lostfound/item_detail.html", context)
''')
    o.replace(V, 'select_related("place")', 'select_related("place", "owner")')
    D = T + "item_detail.html"
    o.replace(D, "{% if user.is_authenticated %}", "{% if item.owner == user %}")
    o.replace(D, '''    {{ item.description|linebreaks }}
''', '''    {{ item.description|linebreaks }}
    <p>
      <strong>Contact:</strong>
      {% if show_contact %}{{ item.contact|default:"Not given" }}{% else %}Hidden{% endif %}
    </p>
''')
    o.replace(T + "item_list.html", '''        {% include "lostfound/_kind.html" %}
''', '''        {% include "lostfound/_kind.html" %}
        {% if item.owner and item.owner == user %}<span class="badge text-bg-primary">My item</span>{% endif %}
        {% if not item.owner %}<span class="badge text-bg-secondary">Sample</span>{% endif %}
''')
    o.replace("lostfound/admin.py", '"place", "date"]', '"place", "date", "owner"]')
    o.replace("lostfound/management/commands/seed_demo.py", "kind=kind, title=title, defaults", "kind=kind, title=title, owner=None, defaults")

LESSON = lesson(
    title="Owners and hidden contact details",
    goal="Connect every item to its owner. Everyone can see the item, but only the owner can change it or see the contact.",
    outcomes=["Link items to users", "Stop users from editing other people's items", "Hide private details from other users"],
    analogy="Think of a notice board in a college. Everyone can read your notice, but only you may change it. Your phone number stays with the office until the right person comes.",
    concepts=[("Owner", "The user who created the row. We save it with a ForeignKey."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Private field", "Data that is saved but not shown to everyone, such as a phone number.")],
    code=[("lostfound/views.py", "def item_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("lostfound/views.py", "def item_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404 page."]),
          ("lostfound/models.py", "def contact_visible_to", 2, "One rule for the contact", ["The rule is in the model, so every page uses the same one.", "Sample items have no owner, so nobody sees a contact."])],
    open="http://127.0.0.1:8000/items/",
    build=["Add `owner` and `contact` to the `Item` model.", "Write `contact_visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `item_create`.", "Use `owner=request.user` in edit and delete.", "Show My item and Sample badges."],
    expected=["Your own item has a My item badge and Edit/Delete buttons", "Another user sees the item, but the contact says Hidden", "Another user cannot open your edit page"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample items have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("The contact is in the page source", "Do not send it to the template and hide it with CSS. Do not print it at all.")],
    task=["Add an owner and a contact to each item.", "Allow only the owner to edit or delete.", "Hide the contact from other users.", "Test with two different accounts."],
    done=["User B gets a 404 on the edit page of user A's item", "User B cannot find the contact, not even in the page source"],
    extra="Add a My items page that shows only the user's own items.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])
