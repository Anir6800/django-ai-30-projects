from common import lesson

T = "plantcare/templates/plantcare/"

def code(o):
    M, V = "plantcare/models.py", "plantcare/views.py"
    o.replace(M, "from django.db import models\n", '''from django.conf import settings
from django.db import models
from django.db.models import Q
''')
    o.replace(M, '''class Disease(models.Model):
''', '''class DiseaseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Shared diseases (no owner) plus the user's own notes."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Disease(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="diseases",
        help_text="Empty means a shared disease that everyone can see",
    )
''')
    o.replace(M, '''    created_at = models.DateTimeField(auto_now_add=True)
''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = DiseaseQuerySet.as_manager()
''')
    o.run("manage.py", "makemigrations", "plantcare", "-n", "disease_owner")
    o.replace(V, 'Disease.objects.select_related("crop")', 'Disease.objects.visible_to(request.user).select_related("crop")')
    o.replace(V, '''def disease_detail(request, pk):
    disease = get_object_or_404(Disease, pk=pk)''', '''def disease_detail(request, pk):
    disease = get_object_or_404(Disease.objects.visible_to(request.user), pk=pk)''')
    for v in ("update", "delete"):
        o.replace(V, f'''def disease_{v}(request, pk):
    disease = get_object_or_404(Disease, pk=pk)''', f'''def disease_{v}(request, pk):
    disease = get_object_or_404(Disease, pk=pk, owner=request.user)''')
    o.replace(V, '''        disease = form.save()
''', '''        disease = form.save(commit=False)
        disease.owner = request.user
        disease.save()
''')
    o.replace(T + "disease_detail.html", "{% if user.is_authenticated %}", "{% if disease.owner == user %}")
    o.replace(T + "disease_list.html", '''        <h2 class="h5 mt-2 mb-1">''', '''        {% if disease.owner_id %}<span class="badge text-bg-primary">My note</span>{% endif %}
        <h2 class="h5 mt-2 mb-1">''')
    o.replace("plantcare/admin.py", '"crop", "main_sign"]\n    list_filter', '"crop", "main_sign", "owner"]\n    list_filter')
    o.replace("plantcare/management/commands/seed_demo.py", "name=name,\n                defaults", "name=name, owner=None,\n                defaults")

LESSON = lesson(
    title="Private notes for each user",
    goal="Connect every new disease note to its owner, so users can see and change only their own notes.",
    outcomes=["Add an owner to a model", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
    concepts=[("Owner", "The user who created the row. We save it with a ForeignKey."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("plantcare/models.py", "class DiseaseQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only the shared diseases.", "Every page uses this same rule."]),
          ("plantcare/views.py", "def disease_create", 9, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("plantcare/views.py", "def disease_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the note exists."])],
    open="http://127.0.0.1:8000/diseases/",
    build=["Add the `owner` field to `Disease`.", "Add `DiseaseQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `disease_create`.", "Use `owner=request.user` in edit and delete.", "Show a My note badge."],
    expected=["Your own disease has a My note badge and Edit/Delete buttons", "Shared diseases have no Edit button", "Another user cannot open your note"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because shared diseases have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each disease.", "Show users only shared diseases and their own notes.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's note", "Shared diseases cannot be edited by normal users"],
    extra="Add a My notes page that shows only the user's own diseases.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])
