from kit import RUN, HOST
from text import K

def code(o):
    o.append(K.M, '''

class Profile(models.Model):
    DAYS = [
        ("mon", "Monday"), ("tue", "Tuesday"), ("wed", "Wednesday"), ("thu", "Thursday"),
        ("fri", "Friday"), ("sat", "Saturday"), ("sun", "Sunday"),
    ]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    name = models.CharField(max_length=80, help_text="Other students will see this name")
    course = models.CharField(max_length=80, help_text="Example: Second year, Computer Science")
    about = models.TextField(max_length=300, blank=True)
    skills = models.ManyToManyField(Skill, related_name="profiles", verbose_name="My skills")
    interests = models.JSONField(default=list)
    free_days = models.JSONField(default=list)
    contact = models.CharField(
        max_length=120, help_text="Email or phone. Only teammates can see it.",
    )
    is_open = models.BooleanField(
        "Show my profile to students who look for a team", default=False
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def interest_names(self):
        return [label for key, label in ProjectIdea.TOPICS if key in self.interests]

    def day_names(self):
        return [label for key, label in self.DAYS if key in self.free_days]
''')
    o.run("manage.py", "makemigrations", "teams", "-n", "profile")
    o.replace(K.F, "import ProjectIdea\n", "import Profile, ProjectIdea\n")
    o.append(K.F, '''

class ProfileForm(BootstrapMixin, forms.ModelForm):
    interests = forms.MultipleChoiceField(
        choices=ProjectIdea.TOPICS, widget=forms.CheckboxSelectMultiple)
    free_days = forms.MultipleChoiceField(
        choices=Profile.DAYS, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Profile
        fields = ["name", "course", "about", "skills", "interests", "free_days",
                  "contact", "is_open"]
        widgets = {
            "about": forms.Textarea(attrs={"rows": 3}),
            "skills": forms.CheckboxSelectMultiple(),
        }
''')
    o.replace(K.V, "import IdeaForm, SignUpForm\nfrom .models import ProjectIdea\n", "import IdeaForm, ProfileForm, SignUpForm\nfrom .models import Profile, ProjectIdea\n")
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
               "intro": "Your contact stays hidden until you join a team with someone."}
    return render(request, "teams/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "teams/profile.html", {"profile": profile})
''')
    K.url(o, "idea_delete", '''
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
''')
    K.page(o, "profile.html", "My profile", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My profile</h1>
  <a class="btn btn-brand" href="{% url 'profile_edit' %}">Edit profile</a>
</div>
<div class="card card-body">
  {% include "teams/_person.html" with person=profile %}
  <hr>
  <p class="mb-1"><strong>Contact:</strong> {{ profile.contact }}
    <span class="text-secondary">(only teammates can see this)</span></p>
  <p class="mb-0"><strong>Team search:</strong>
    {% if profile.is_open %}Your profile can be found{% else %}Your profile is hidden{% endif %}</p>
</div>''')
    o.write(K.T + "_person.html", '''
<h2 class="h5 mb-1">{{ person.name }}</h2>
<p class="text-secondary mb-2">{{ person.course }}</p>
{% if person.about %}<p>{{ person.about }}</p>{% endif %}
<p class="mb-2">
  {% for skill in person.skills.all %}
    <span class="badge text-bg-light border">{{ skill }}</span>
  {% endfor %}
</p>
<p class="small mb-1"><strong>Interests:</strong> {{ person.interest_names|join:", " }}</p>
<p class="small mb-0"><strong>Free days:</strong> {{ person.day_names|join:", " }}</p>
''')
    K.nav(o, "Ideas", "profile", "My profile", start=True)
    o.replace("teams/admin.py", "import ProjectIdea, Skill", "import Profile, ProjectIdea, Skill")
    o.append("teams/admin.py", '''

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["name", "course", "is_open"]
    list_filter = ["is_open"]
''')
    o.replace(K.SEED, "from django.core", "from django.contrib.auth.models import User\nfrom django.core")
    o.replace(K.SEED, "import ProjectIdea, Skill", "import Profile, ProjectIdea, Skill")
    o.replace(K.SEED, '''

class Command(BaseCommand):
    help = "Add sample skills and project ideas"
''', '''
# Invented students. They have no password, so nobody can log in as them.
STUDENTS = [
    ("Meera Sample", "Second year, IT", ["UI Design", "Graphic Design", "HTML and CSS"],
     ["web", "education"], ["mon", "wed", "sat"]),
    ("Arjun Sample", "Third year, Computer", ["Django", "Python", "SQL", "Git"],
     ["web", "ai"], ["tue", "sat", "sun"]),
    ("Fatima Sample", "Second year, Computer", ["Testing", "Writing", "SQL", "Planning"],
     ["education", "health"], ["wed", "fri", "sat"]),
    ("Karan Sample", "Third year, IT", ["Android", "Java", "REST APIs"],
     ["mobile", "games"], ["mon", "thu", "sun"]),
    ("Divya Sample", "Final year, Data Science", ["Machine Learning", "Python", "Data Analysis", "Charts"],
     ["ai", "health"], ["sat", "sun"]),
    ("Joseph Sample", "Second year, Electronics", ["Arduino", "Sensors", "C++"],
     ["green", "games"], ["tue", "thu", "sat"]),
    ("Nila Sample", "First year, Computer", ["JavaScript", "React", "HTML and CSS", "Git"],
     ["web", "games"], ["wed", "sat", "sun"]),
    ("Rohan Sample", "Third year, Management", ["Public Speaking", "Planning", "Excel", "Video Editing"],
     ["education", "green"], ["mon", "fri"]),
]


class Command(BaseCommand):
    help = "Add sample skills, project ideas and students"
''')
    o.replace(K.SEED, '''        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Skill.objects.count()} skills, {ProjectIdea.objects.count()} ideas"
        ))
''', '''        for number, (name, course, skills, interests, days) in enumerate(STUDENTS, start=1):
            user, created = User.objects.get_or_create(username=f"sample_{number}")
            if created:
                user.set_unusable_password()
                user.save()
            profile, _ = Profile.objects.update_or_create(user=user, defaults={
                "name": name, "course": course, "interests": interests, "free_days": days,
                "contact": f"90000 0000{number}", "is_open": True,
            })
            profile.skills.set(Skill.objects.filter(name__in=skills))
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Skill.objects.count()} skills, "
            f"{ProjectIdea.objects.filter(owner=None).count()} ideas, {len(STUDENTS)} sample students"
        ))
''')

LESSON = dict(
    title="Student profiles",
    goal="Let each student save skills, interests and free days, and choose if others can find them.",
    outcomes=["Connect one profile to one user", "Save checkbox lists in a JSONField", "Ask before showing personal details"],
    analogy="A profile is like the card on a hostel notice board: name, what you are good at and when you are free. You decide whether to pin it up, and you do not write your phone number on it.",
    concepts=[("OneToOneField", "One user has exactly one profile."),
              ("JSONField", "One column that can keep a Python list, such as free days."),
              ("Consent", "The person agrees first. Here the profile is hidden until the box is ticked.")],
    code=[(K.F, "class ProfileForm", 10, "Checkbox lists", ["`MultipleChoiceField` returns a list of ticked keys.", "Wrong keys are refused automatically."]),
          (K.V, "def profile_edit", 11, "One page for new and old profiles", ["`first()` returns None when there is no profile yet.", "The user always comes from the login."]),
          (K.M, "contact = models", 6, "Private by default", ["`default=False` hides new profiles.", "The contact is shown only to teammates later."])],
    run=RUN, open=f"{HOST}/profile/edit/",
    build=["Create the `Profile` model and migrate.", "Write `ProfileForm` with three checkbox lists.", "Add the `profile_edit` and `profile` views and URLs.", "Create `profile.html` and `_person.html`.", "Add 8 invented students to `seed_demo`."],
    expected=["The form shows checkboxes for skills, interests and days", "Your profile page shows badges for your skills", "The page says if your profile is hidden or can be found"],
    mistakes=[("`RelatedObjectDoesNotExist: User has no profile`", "Use `Profile.objects.filter(user=...).first()`."),
              ("The skills are empty after saving", "Call `form.save_m2m()` after `profile.save()`."),
              ("A list is saved as text", "Use `JSONField(default=list)` and `MultipleChoiceField`.")],
    task=["Create a Profile model with one profile per user.", "Use checkboxes for skills, interests and free days.", "Hide new profiles until the student agrees.", "Add 8 sample students with invented names."],
    done=["You can edit your profile and see the changes", "A new profile is hidden until you tick the box"],
    extra="Add a field for the college name and show it on the profile.",
    quiz=[("Which field connects one user with one profile?", "OneToOneField"),
          ("Why is is_open False at the start?", "The student must agree before others can find the profile."),
          ("What can a JSONField store?", "Lists, dictionaries, numbers and text.")])
