from kit import RUN, HOST
from text import K

def code(o):
    o.append(K.M, '''

class Profile(models.Model):
    TIMES = [
        ("wd_morning", "Weekday mornings"), ("wd_evening", "Weekday evenings"),
        ("we_morning", "Weekend mornings"), ("we_evening", "Weekend evenings"),
    ]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    name = models.CharField(max_length=80, help_text="Other students will see this name")
    about = models.TextField(max_length=300, blank=True)
    teaches = models.ManyToManyField(
        Skill, related_name="teachers", verbose_name="I can teach")
    learns = models.ManyToManyField(
        Skill, related_name="learners", verbose_name="I want to learn")
    free_times = models.JSONField(default=list)
    is_open = models.BooleanField("Show my profile to other students", default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def time_names(self):
        return [label for key, label in self.TIMES if key in self.free_times]
''')
    o.run("manage.py", "makemigrations", "exchange", "-n", "profile")
    o.replace(K.F, "import Skill\n", "import Profile, Skill\n")
    o.append(K.F, '''

class ProfileForm(BootstrapMixin, forms.ModelForm):
    free_times = forms.MultipleChoiceField(
        choices=Profile.TIMES, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Profile
        fields = ["name", "about", "teaches", "learns", "free_times", "is_open"]
        widgets = {
            "about": forms.Textarea(attrs={
                "rows": 2, "placeholder": "Please do not write your phone number or address"}),
            "teaches": forms.CheckboxSelectMultiple(),
            "learns": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ["teaches", "learns"]:
            self.fields[name].queryset = Skill.objects.filter(is_approved=True)

    def clean(self):
        data = super().clean()
        both = set(data.get("teaches", [])) & set(data.get("learns", []))
        if both:
            names = ", ".join(sorted(skill.name for skill in both))
            raise forms.ValidationError(f"You cannot teach and learn the same: {names}.")
        return data
''')
    o.replace(K.V, "import SignUpForm, SkillForm\nfrom .models import Skill\n", "import ProfileForm, SignUpForm, SkillForm\nfrom .models import Profile, Skill\n") if "import SignUpForm, SkillForm" in (o.root / K.V).read_text() else o.replace(K.V, "import SkillForm, SignUpForm\nfrom .models import Skill\n", "import ProfileForm, SignUpForm, SkillForm\nfrom .models import Profile, Skill\n")
    o.append(K.V, '''

@login_required
def profile_edit(request):
    profile = Profile.objects.filter(user=request.user).first()
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        profile = form.save(commit=False)
        profile.user = request.user
        profile.save()
        form.save_m2m()
        messages.success(request, "Profile saved.")
        return redirect("profile")
    context = {"form": form, "heading": "My profile",
               "intro": "Tick what you can teach and what you want to learn."}
    return render(request, "exchange/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "exchange/profile.html", {"profile": profile})
''')
    K.url(o, "skill_delete", '''
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
''')
    K.page(o, "profile.html", "My profile", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My profile</h1>
  <a class="btn btn-brand" href="{% url 'profile_edit' %}">Edit profile</a>
</div>
<div class="card card-body">
  {% include "exchange/_person.html" with person=profile %}
  <hr>
  <p class="mb-0"><strong>Search:</strong>
    {% if profile.is_open %}Other students can find you{% else %}Your profile is hidden{% endif %}</p>
</div>
<div class="alert alert-info mt-3 mb-0">
  Stay safe: meet in a public place at your college, and do not share your address or passwords.
</div>''')
    o.write(K.T + "_person.html", '''
<h2 class="h5 mb-1">{{ person.name }}</h2>
{% if person.about %}<p class="text-secondary">{{ person.about }}</p>{% endif %}
<p class="mb-2"><strong class="small">Teaches:</strong>
  {% for skill in person.teaches.all %}<span class="badge text-bg-success">{{ skill }}</span> {% endfor %}</p>
<p class="mb-2"><strong class="small">Wants to learn:</strong>
  {% for skill in person.learns.all %}<span class="badge text-bg-primary">{{ skill }}</span> {% endfor %}</p>
<p class="small mb-0"><strong>Free:</strong> {{ person.time_names|join:", " }}</p>
''')
    K.nav(o, "Skills", "profile", "My profile", start=True)
    o.replace("exchange/admin.py", "import Skill", "import Profile, Skill")
    o.append("exchange/admin.py", '''

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["name", "is_open"]
    list_filter = ["is_open"]
''')
    o.replace(K.SEED, "from django.core", "from django.contrib.auth.models import User\nfrom django.core")
    o.replace(K.SEED, "import Skill\n", "import Profile, Skill\n")
    o.replace(K.SEED, "\n\nclass Command", '''
# Invented students: name, teaches, wants to learn, free times.
# They have no password, so nobody can log in as them.
STUDENTS = [
    ("Meera Sample", ["Guitar", "Hindi"], ["Python Programming", "Excel"], ["wd_evening", "we_morning"]),
    ("Arjun Sample", ["Python Programming", "Chess"], ["Guitar", "Photography"], ["wd_evening"]),
    ("Fatima Sample", ["Pencil Sketching", "Spoken English"], ["Web Page Design"], ["we_morning", "we_evening"]),
    ("Karan Sample", ["Badminton", "Bicycle Repair"], ["Spoken English", "Excel"], ["wd_morning"]),
    ("Divya Sample", ["Photography", "French Basics"], ["Excel", "Cooking Dal and Rice"], ["we_evening"]),
    ("Joseph Sample", ["Cooking Dal and Rice", "Guitar"], ["French Basics"], ["we_morning"]),
    ("Nila Sample", ["Kathak Basics", "Sign Language Basics"], ["Python Programming"], ["wd_morning", "we_evening"]),
    ("Rohan Sample", ["Web Page Design", "Stitching Repairs"], ["Chess", "Hindi"], ["wd_evening", "we_evening"]),
]


class Command''')
    o.replace(K.SEED, '''        self.stdout.write(self.style.SUCCESS(f"Ready: {len(SKILLS)} skills"))
''', '''        for number, (name, teaches, learns, times) in enumerate(STUDENTS, start=1):
            user, created = User.objects.get_or_create(username=f"sample_{number}")
            if created:
                user.set_unusable_password()
                user.save()
            profile, _ = Profile.objects.update_or_create(user=user, defaults={
                "name": name, "free_times": times, "is_open": True,
            })
            profile.teaches.set(Skill.objects.filter(name__in=teaches))
            profile.learns.set(Skill.objects.filter(name__in=learns))
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {len(SKILLS)} skills, {len(STUDENTS)} sample students"))
''')

LESSON = dict(
    title="Profiles: teach and learn",
    goal="Let each student list what they can teach, what they want to learn and when they are free.",
    outcomes=["Connect one profile to one user", "Use two many-to-many links to the same table", "Check two fields together in a form"],
    analogy="A profile is like a card with two sides. The front says what you can give. The back says what you need. A good swap partner has the opposite card.",
    concepts=[("OneToOneField", "One user has exactly one profile."),
              ("related_name", "The name for the way back: `skill.teachers` and `skill.learners`."),
              ("Consent", "The person agrees first. Here the profile is hidden until the box is ticked.")],
    code=[(K.M, "teaches = models", 6, "Two links to one table", ["Both fields point to Skill.", "Different `related_name` values stop a name clash.", "`default=False` hides new profiles."]),
          (K.F, "def clean(self)", 7, "Check two fields together", ["`clean` runs after all single fields.", "`&` finds skills that are ticked in both lists."]),
          (K.V, "def profile_edit", 10, "One page for new and old profiles", ["`first()` returns None when there is no profile yet.", "The user always comes from the login."])],
    run=RUN, open=f"{HOST}/profile/edit/",
    build=["Create the `Profile` model and migrate.", "Write `ProfileForm` with checkbox lists.", "Add the `clean` rule.", "Add the `profile_edit` and `profile` views and URLs.", "Create `profile.html` and `_person.html`.", "Add 8 invented students to `seed_demo`."],
    expected=["The form shows checkboxes for teaching, learning and free times", "Your profile page shows green and blue badges", "Ticking the same skill on both sides shows an error"],
    mistakes=[("`Reverse accessor clashes`", "Give each link to Skill its own `related_name`."),
              ("The skills are empty after saving", "Call `form.save_m2m()` after `profile.save()`."),
              ("`User has no profile`", "Use `Profile.objects.filter(user=...).first()`.")],
    task=["Create a Profile model with one profile per user.", "Add checkbox lists for teaching, learning and free times.", "Do not allow the same skill on both sides.", "Add 8 sample students with invented names."],
    done=["You can edit your profile and see the changes", "A new profile is hidden until you tick the box"],
    extra="On the skill page, show how many open students teach it, using skill.teachers.",
    quiz=[("Why do we need two different related_name values?", "Both links point to Skill, so the ways back need different names."),
          ("Which method checks two fields together?", "clean()"),
          ("Why is is_open False at the start?", "The student must agree before others can find the profile.")])
