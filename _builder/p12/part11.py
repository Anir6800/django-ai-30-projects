from text import K

def code(o):
    o.replace(K.M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\nfrom django.db.models import Q\n")
    o.replace(K.M, "class ProjectIdea(models.Model):\n", '''class IdeaQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample ideas (no owner) plus the user's own ideas."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class ProjectIdea(models.Model):
''')
    o.replace(K.M, '''    title = models.CharField(max_length=120)
''', '''    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="ideas",
        help_text="Empty means a sample idea that everyone can see",
    )
    title = models.CharField(max_length=120)
''')
    o.replace(K.M, '''    created_at = models.DateTimeField(auto_now_add=True)
''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = IdeaQuerySet.as_manager()
''')
    o.run("manage.py", "makemigrations", "teams", "-n", "idea_owner")
    K.owner11(o, m2m=True)
    o.replace(K.T + "idea_list.html", '''        <h2 class="h5 mb-1">{{ idea.title }}</h2>
''', '''        <span class="badge {% if idea.owner %}text-bg-success{% else %}text-bg-secondary{% endif %} float-end">
          {% if idea.owner %}My idea{% else %}Sample{% endif %}
        </span>
        <h2 class="h5 mb-1">{{ idea.title }}</h2>
''')
    o.replace("teams/admin.py", '"topic", "created_at"', '"topic", "owner", "created_at"')
    o.replace(K.SEED, "title=title, defaults", "title=title, owner=None, defaults")

LESSON = K.L11(
    goal="Connect every idea to its owner, so students can see and change only their own ideas.",
    code=[(K.M, "class IdeaQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample ideas.", "Every page uses this same rule."]),
          (K.V, "def idea_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "The owner comes from the login, never from the form.", "`save_m2m()` saves the ticked skills afterwards."]),
          (K.V, "def idea_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the idea exists."])],
    build=["Add the `owner` field to `ProjectIdea`.", "Add `IdeaQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `idea_create` and call `save_m2m()`.", "Use `owner=request.user` in edit and delete.", "Show a My idea or Sample badge."],
    expected=["Sample ideas have a grey badge", "Your own idea has a green badge and Edit/Delete buttons", "Another user cannot open your idea"],
    mistakes=[("The ticked skills are not saved", "Call `form.save_m2m()` after `idea.save()`."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each idea.", "Show users only sample ideas and their own ideas.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's idea", "Sample ideas cannot be edited by normal users"],
    extra="Add a My ideas page that shows only the user's own ideas.")
