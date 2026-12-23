from text import K

def code(o):
    o.replace(K.M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\nfrom django.db.models import Q\n")
    o.replace(K.M, "class Skill(models.Model):\n", '''class SkillQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Approved skills plus the user's own new skills."""
        if user.is_authenticated:
            return self.filter(Q(is_approved=True) | Q(owner=user))
        return self.filter(is_approved=True)


class Skill(models.Model):
''')
    o.replace(K.M, '''    name = models.CharField(max_length=60, unique=True)
''', '''    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="added_skills",
        help_text="Empty means a sample skill",
    )
    is_approved = models.BooleanField(default=False, help_text="Tick to show it to everyone")
    name = models.CharField(max_length=60, unique=True)
''')
    o.replace(K.M, '''    created_at = models.DateTimeField(auto_now_add=True)
''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = SkillQuerySet.as_manager()
''')
    o.run("manage.py", "makemigrations", "exchange", "-n", "skill_owner")
    K.owner11(o)
    # After approval other students depend on the skill, so it can no longer be changed.
    for v in ("update", "delete"):
        o.replace(K.V, f"def skill_{v}(request, pk):\n    skill = get_object_or_404(Skill, pk=pk, owner=request.user)", f"def skill_{v}(request, pk):\n    skill = get_object_or_404(Skill, pk=pk, owner=request.user, is_approved=False)")
    o.replace(K.V, 'messages.success(request, "Skill added.")', 'messages.success(request, "Skill added. A teacher will check it soon.")')
    o.replace(K.T + "skill_detail.html", "{% if skill.owner == user %}", "{% if skill.owner == user and not skill.is_approved %}")
    o.replace(K.T + "skill_list.html", '''        <h2 class="h5 mb-1">{{ skill.name }}</h2>
''', '''        {% if not skill.is_approved %}
        <span class="badge text-bg-warning float-end">Waiting for approval</span>
        {% endif %}
        <h2 class="h5 mb-1">{{ skill.name }}</h2>
''')
    o.replace("exchange/admin.py", '''    list_display = ["name", "category", "created_at"]
    list_filter = ["category"]
''', '''    list_display = ["name", "category", "owner", "is_approved", "created_at"]
    list_editable = ["is_approved"]
    list_filter = ["is_approved", "category"]
''')
    o.replace(K.SEED, '''            Skill.objects.get_or_create(name=name, defaults={
                "category": category, "description": description,
                "first_session": first_session,
            })
        self.stdout.write(self.style.SUCCESS(f"Ready: {Skill.objects.count()} skills"))
''', '''            Skill.objects.update_or_create(name=name, defaults={
                "category": category, "description": description,
                "first_session": first_session,
                "is_approved": True,
            })
        self.stdout.write(self.style.SUCCESS(f"Ready: {len(SKILLS)} skills"))
''')

LESSON = K.L11(
    title="Owners and approval",
    goal="Connect every new skill to the student who added it, and show it to others only after approval.",
    outcomes=["Add a ForeignKey", "Filter data by the logged-in user", "Let a teacher approve new content"],
    analogy="Think of a college magazine. Anyone can hand in an article, but only the writer and the editor can see it until the editor says yes.",
    concepts=[("ForeignKey", "A link from one table to another. One user can add many skills."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Moderation", "A trusted person checks new content before everyone sees it.")],
    code=[(K.M, "class SkillQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only approved skills.", "Every page uses this same rule."]),
          (K.V, "skill = form.save(commit", 5, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "The owner comes from the login, never from the form."]),
          (K.V, "def skill_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Approved skills cannot be changed, because others use them."])],
    build=["Add the `owner` and `is_approved` fields to `Skill`.", "Add `SkillQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`, then run `seed_demo` again.", "Set the owner in `skill_create`.", "Check the owner in edit and delete.", "Approve a new skill in the admin panel."],
    expected=["Your new skill has a yellow Waiting for approval badge", "Another user cannot see it", "After approval in the admin, everyone can see it"],
    mistakes=[("All sample skills disappeared", "Run `python manage.py seed_demo` again. It approves the samples."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner and an approval box to each skill.", "Show new skills only to the owner until they are approved.", "Allow only the owner to edit or delete before approval.", "Test with two accounts and the admin panel."],
    done=["User B gets a 404 when opening user A's new skill", "After approval user B can open it"],
    extra="Add an admin action that approves many skills at once.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Why do we approve new skills?", "To stop wrong, double or rude content before everyone sees it.")])
