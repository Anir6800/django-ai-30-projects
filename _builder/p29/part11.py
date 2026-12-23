from common import lesson

T = "plantid/templates/plantid/"

def code(o):
    M, V = "plantid/models.py", "plantid/views.py"
    o.replace(M, "from django.db import models\n", '''from django.conf import settings
from django.db import models
from django.db.models import Q
''')
    o.replace(M, '''class Plant(models.Model):
''', '''class PlantQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Shared plants (no owner) plus the user's own plants."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Plant(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="plants",
        help_text="Empty means a shared plant that everyone can see",
    )
''')
    o.replace(M, '''    created_at = models.DateTimeField(auto_now_add=True)
''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = PlantQuerySet.as_manager()
''')
    o.run("manage.py", "makemigrations", "plantid", "-n", "plant_owner")
    o.replace(V, 'Plant.objects.select_related("plant_type")', 'Plant.objects.visible_to(request.user).select_related("plant_type")')
    o.replace(V, '''def plant_detail(request, pk):
    plant = get_object_or_404(Plant, pk=pk)''', '''def plant_detail(request, pk):
    plant = get_object_or_404(Plant.objects.visible_to(request.user), pk=pk)''')
    for v in ("update", "delete"):
        o.replace(V, f'''def plant_{v}(request, pk):
    plant = get_object_or_404(Plant, pk=pk)''', f'''def plant_{v}(request, pk):
    plant = get_object_or_404(Plant, pk=pk, owner=request.user)''')
    o.replace(V, '''        plant = form.save()
''', '''        plant = form.save(commit=False)
        plant.owner = request.user
        plant.save()
''')
    o.replace(T + "plant_detail.html", "{% if user.is_authenticated %}", "{% if plant.owner == user %}")
    o.replace(T + "plant_list.html", '''        <h2 class="h5 mt-2 mb-1">''', '''        {% if plant.owner_id %}<span class="badge text-bg-primary">Added by me</span>{% endif %}
        <h2 class="h5 mt-2 mb-1">''')
    o.replace("plantid/admin.py", '"plant_type", "leaf_shape"]\n    list_filter', '"plant_type", "leaf_shape", "owner"]\n    list_filter')
    o.replace("plantid/management/commands/seed_demo.py", "(name=name, defaults=details)", "(\n                name=name, owner=None, defaults=details)")

LESSON = lesson(
    title="Private plants for each user",
    goal="Connect every new plant to its owner, so users can see and change only their own plants.",
    outcomes=["Add an owner to a model", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
    concepts=[("Owner", "The user who created the row. We save it with a ForeignKey."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("plantid/models.py", "class PlantQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only the shared plants.", "Every page uses this same rule."]),
          ("plantid/views.py", "def plant_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("plantid/views.py", "def plant_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the plant exists."])],
    open="http://127.0.0.1:8000/plants/",
    build=["Add the `owner` field to `Plant`.", "Add `PlantQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `plant_create`.", "Use `owner=request.user` in edit and delete.", "Show an Added by me badge."],
    expected=["Your own plant has an Added by me badge and Edit/Delete buttons", "Shared plants have no Edit button", "Another user cannot open your plant"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because shared plants have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each plant.", "Show users only shared plants and their own plants.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's plant", "Shared plants cannot be edited by normal users"],
    extra="Add an Added by me page that shows only the user's own plants.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])
