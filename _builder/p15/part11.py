from text import K

def code(o):
    o.replace(K.M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\n")
    o.replace(K.M, "class Entry(models.Model):\n", '''class EntryQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Users see only their own entries. Guests see only the invented samples."""
        if user.is_authenticated:
            return self.filter(owner=user)
        return self.filter(owner=None)


class Entry(models.Model):
''')
    o.replace(K.M, '''    date = models.DateField(default=timezone.localdate)
''', '''    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="entries",
        help_text="Empty means an invented sample entry",
    )
    date = models.DateField(default=timezone.localdate)
''')
    o.replace(K.M, '''    created_at = models.DateTimeField(auto_now_add=True)
''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = EntryQuerySet.as_manager()
''')
    o.run("manage.py", "makemigrations", "journal", "-n", "entry_owner")
    K.owner11(o)
    o.replace(K.T + "entry_list.html", '''{% for entry in entries %}
''', '''{% if not user.is_authenticated %}
<div class="alert alert-info">These are invented sample entries.
  <a href="{% url 'signup' %}">Sign up</a> to write your own. Only you can read them.</div>
{% endif %}

{% for entry in entries %}
''')
    o.replace(K.T + "entry_list.html", "<p>No entries found.</p>", "<p>Nothing here yet. Write when you feel like it.</p>")
    o.replace("journal/admin.py", '''    list_filter = ["mood"]
''', '''    list_filter = ["mood"]

    def get_queryset(self, request):
        """Staff must not read private journals, so only samples are listed."""
        return super().get_queryset(request).filter(owner=None)
''')
    o.replace(K.SEED, "update_or_create(text=text, defaults", "update_or_create(text=text, owner=None, defaults")

LESSON = K.L11(
    title="Only you can read your journal",
    goal="Connect every entry to its owner, so nobody else can read it, not even staff in the admin.",
    code=[(K.M, "class EntryQuerySet", 6, "One rule, used everywhere", ["Logged-in users get only their own entries.", "Guests see only the invented samples.", "Every page uses this same rule."]),
          (K.V, "entry = form.save(commit", 5, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "The owner comes from the login, never from the form."]),
          ("journal/admin.py", "def get_queryset", 3, "Close the staff door too", ["The admin lists only sample entries.", "A person with the database file could still read them, because the text is not encrypted."])],
    build=["Add the `owner` field to `Entry`.", "Add `EntryQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `entry_create`.", "Use `owner=request.user` in edit and delete.", "Hide private entries in the admin."],
    expected=["Guests see sample entries and a sign-up note", "After login you see only your own entries", "Another user and the admin cannot open your entry"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample entries have no owner."),
              ("Only the link is hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each entry.", "Show users only their own entries.", "Allow only the owner to edit or delete.", "Test with two accounts and the admin panel."],
    done=["User B gets a 404 when opening user A's entry", "The admin shows only sample entries"],
    extra="Read about encryption: how could the text be stored so that even the database owner cannot read it?")
