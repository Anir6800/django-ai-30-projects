from kit import RUN, HOST
from text import K

def code(o):
    o.append(K.M, '''

class Profile(models.Model):
    GOALS = [
        ("general", "Feel fit in daily life"), ("strength", "Get stronger"),
        ("stamina", "Have more stamina"), ("flexibility", "Move more easily"),
    ]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    goal = models.CharField(max_length=20, choices=GOALS, default="general")
    level = models.PositiveSmallIntegerField(choices=Exercise.LEVELS, default=1)
    days = models.PositiveSmallIntegerField("Days per week", default=3)
    minutes = models.PositiveSmallIntegerField("Minutes per day", default=20)
    equipment = models.JSONField(default=list, blank=True)
    limits = models.JSONField(default=list, blank=True)
    low_impact = models.BooleanField(default=True)

    def __str__(self):
        return f"Profile of {self.user}"

    def equipment_names(self):
        return [label for key, label in Exercise.EQUIPMENT if key in self.equipment]

    def limit_names(self):
        return [label for key, label in Exercise.LIMITS if key in self.limits]
''')
    o.run("manage.py", "makemigrations", "fitness", "-n", "profile")
    o.append(K.F, '''

class ProfileForm(BootstrapMixin, forms.ModelForm):
    days = forms.IntegerField(
        label="Days per week", min_value=2, max_value=6, initial=3,
        help_text="2 to 6. There is always at least one rest day.")
    minutes = forms.IntegerField(
        label="Minutes per day", min_value=10, max_value=45, initial=20,
        help_text="10 to 45, with warm-up and cool-down. Short is fine.")
    equipment = forms.MultipleChoiceField(
        label="I have", choices=Exercise.EQUIPMENT[1:], required=False,
        widget=forms.CheckboxSelectMultiple)
    limits = forms.MultipleChoiceField(
        label="Sore or weak areas", choices=Exercise.LIMITS, required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text="Exercises that use this area a lot are left out. Only you can see this.")
    is_ready = forms.BooleanField(
        label="I feel well enough to exercise, or a doctor said it is okay",
        error_messages={"required": "Please talk to a doctor first."})

    class Meta:
        model = Profile
        fields = ["goal", "level", "days", "minutes", "equipment", "limits", "low_impact"]
        labels = {"low_impact": "Only low-impact exercises, no jumping"}
''')
    V = K.V
    text = (o.root / V).read_text()
    old = next(l for l in text.splitlines() if l.startswith("from .forms import"))
    o.replace(V, old + "\nfrom .models import Exercise\n", "from .forms import ExerciseForm, ProfileForm, SignUpForm\nfrom .models import Exercise, Profile\n")
    fold = next(l for l in (o.root / K.F).read_text().splitlines() if l.startswith("from .models import"))
    o.replace(K.F, fold, "from .models import Exercise, Profile")
    o.append(V, '''

@login_required
def profile_edit(request):
    profile = Profile.objects.filter(user=request.user).first() or Profile(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("profile")
    context = {"form": form, "heading": "My profile",
               "intro": "Your answers are used only to choose exercises for you."}
    return render(request, "fitness/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "fitness/profile.html", {"profile": profile})
''')
    K.url(o, "exercise_delete", '''
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
''')
    K.page(o, "profile.html", "My profile", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My profile</h1>
  <a class="btn btn-brand" href="{% url 'profile_edit' %}">Edit profile</a>
</div>
<div class="card card-body">
  <h2 class="h5">{{ profile.get_goal_display }}</h2>
  <p>{{ profile.days }} days a week, {{ profile.minutes }} minutes a day,
    level: {{ profile.get_level_display|lower }}</p>
  <p class="mb-1"><strong>Equipment:</strong> {{ profile.equipment_names|join:", "|default:"None needed" }}</p>
  <p class="mb-1"><strong>Be careful with:</strong> {{ profile.limit_names|join:", "|default:"Nothing special" }}</p>
  <p class="mb-0"><strong>Jumping:</strong> {{ profile.low_impact|yesno:"No, only low impact,Yes, that is fine" }}</p>
</div>
<div class="alert alert-info mt-3 mb-0">
  New pain, a fresh injury, or not sure? Ask a doctor or physiotherapist before you use a plan.
</div>''')
    K.nav(o, "Exercises", "profile", "My profile", start=True)

LESSON = dict(
    title="A profile with limits",
    goal="Ask for goal, level, days, minutes, equipment and sore areas, so the plan can fit the person.",
    outcomes=["Connect one profile to one user", "Limit numbers in a form", "Ask only for data you really need"],
    analogy="A good tailor measures you before cutting the cloth. The profile is our measuring tape. We measure only what the plan needs.",
    concepts=[("OneToOneField", "One user has exactly one profile."),
              ("min_value and max_value", "The form refuses numbers outside this range."),
              ("Health data", "Information about the body. Collect little and keep it private.")],
    code=[(K.M, "goal = models", 7, "What the plan needs", ["There is no field for weight or body size.", "`equipment` and `limits` are lists."]),
          (K.F, "days = forms", 6, "Safe ranges", ["At most 6 days, so there is always a rest day.", "The same check runs in the browser and on the server."]),
          (K.F, "is_ready = forms", 3, "A safety question", ["A required checkbox must be ticked every time.", "Without it the form shows a clear message."])],
    run=RUN, open=f"{HOST}/profile/edit/",
    build=["Create the `Profile` model and migrate.", "Write `ProfileForm` with ranges and checkbox lists.", "Add the required safety checkbox.", "Add the `profile_edit` and `profile` views and URLs.", "Create `profile.html`.", "Do not show profiles in the admin panel. They hold health data."],
    expected=["The form shows goals, days, minutes and sore areas", "7 days or 90 minutes shows an error", "Without the safety tick the profile is not saved"],
    mistakes=[("`NOT NULL constraint failed: user_id`", "Start with `Profile(user=request.user)`."),
              ("The equipment list is not saved", "Add the field name to `fields` in `Meta`."),
              ("`User has no profile`", "Use `Profile.objects.filter(user=...).first()`.")],
    task=["Create a Profile model with one profile per user.", "Allow 2 to 6 days and 10 to 45 minutes.", "Add checkboxes for equipment and sore areas.", "Require the safety checkbox."],
    done=["You can edit your profile and see the changes", "Nobody else can see your sore areas"],
    extra="Add a field for the best time of day: morning or evening.",
    quiz=[("Why is 6 the highest number of days?", "The body needs at least one rest day each week."),
          ("Why do we not ask for body weight?", "The plan does not need it. Ask only for data you use."),
          ("What does OneToOneField mean?", "One user has exactly one profile.")])
