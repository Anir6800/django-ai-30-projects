from text import K

def code(o):
    o.replace(K.M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\nfrom django.db.models import Q\n")
    o.replace(K.M, "class Exercise(models.Model):\n", '''class ExerciseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Everyone sees the samples. Users also see their own exercises."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Exercise(models.Model):
''')
    o.replace(K.M, '''    name = models.CharField(max_length=60)
''', '''    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="exercises",
        help_text="Empty means a sample exercise that everyone can see",
    )
    name = models.CharField(max_length=60)
''')
    o.replace(K.M, '''    how_to = models.TextField("How to do it")
''', '''    how_to = models.TextField("How to do it")

    objects = ExerciseQuerySet.as_manager()
''')
    o.run("manage.py", "makemigrations", "fitness", "-n", "exercise_owner")
    K.owner11(o)
    o.replace(K.T + "exercise_list.html", '''        <h2 class="h5 mb-1">{{ exercise.name }}</h2>
''', '''        {% if exercise.owner %}<span class="badge text-bg-info float-end">Mine</span>{% endif %}
        <h2 class="h5 mb-1">{{ exercise.name }}</h2>
''')
    o.replace("fitness/admin.py", '"equipment", "low_impact"]\n    list_filter', '"equipment", "low_impact", "owner"]\n    list_filter')
    o.replace(K.SEED, "get_or_create(name=name, defaults=dict(zip(fields, values)))", "get_or_create(\n                name=name, owner=None, defaults=dict(zip(fields, values)))")

LESSON = K.L11(
    code=[(K.M, "class ExerciseQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only the samples.", "Every page uses this same rule."]),
          (K.V, "exercise = form.save(commit", 5, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "The owner comes from the login, never from the form."]),
          (K.V, "def exercise_update", 2, "Block other users", ["The search includes `owner=request.user`.", "Sample exercises have no owner, so nobody can change them here."])],
    build=["Add the `owner` field to `Exercise`.", "Add `ExerciseQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `exercise_create`.", "Use `owner=request.user` in edit and delete.", "Show the Edit button only to the owner."],
    expected=["Your exercise has a blue Mine badge", "Another user cannot see your exercise", "Sample exercises have no Edit button"],
    task=["Add an owner to each exercise.", "Show users the samples and their own exercises.", "Allow only the owner to edit or delete.", "Test with two accounts."],
    done=["User B gets a 404 when opening user A's exercise", "Samples are visible to everyone"],
    extra="Add a page that shows only the exercises you added.")
