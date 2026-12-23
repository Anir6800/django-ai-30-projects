from kit import RUN, HOST
from text import K

def code(o):
    o.replace(K.M, "from django.conf import settings\nfrom django.db import models\nfrom django.db.models import Q\n", "from datetime import timedelta\n\nfrom django.conf import settings\nfrom django.db import models\nfrom django.db.models import Q\nfrom django.utils import timezone\n")
    o.append(K.M, '''

class Plan(models.Model):
    """A saved week. It keeps its own copy of the steps, so later changes do not affect it."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="plans"
    )
    start = models.DateField(default=timezone.localdate)
    goal = models.CharField(max_length=20, choices=Profile.GOALS)
    week = models.JSONField()
    tips = models.TextField()
    source = models.CharField(max_length=10, default="demo")

    class Meta:
        ordering = ["-start", "-id"]

    def __str__(self):
        return f"Week from {self.start:%d %b %Y}"

    def days(self):
        """The 7 days with their date and the workout log, if there is one."""
        logs = {log.day: log for log in self.logs.all()}
        return [
            {**day, "date": self.start + timedelta(days=day["number"]),
             "log": logs.get(day["number"])}
            for day in self.week
        ]


class WorkoutLog(models.Model):
    EFFORTS = [(1, "Easy"), (2, "Just right"), (3, "Too hard")]
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name="logs")
    day = models.PositiveSmallIntegerField()
    date = models.DateField(default=timezone.localdate)
    minutes = models.PositiveSmallIntegerField()
    effort = models.PositiveSmallIntegerField(choices=EFFORTS, default=2)

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["plan", "day"], name="one_log_for_each_day"),
        ]

    def __str__(self):
        return f"Day {self.day + 1} of {self.plan}"
''')
    o.run("manage.py", "makemigrations", "fitness", "-n", "plan")
    o.write(K.S + "plans.py", '''
"""Saves a week and marks workouts as done."""
from django.utils import timezone

from fitness.models import Exercise, Plan

from .ai import get_tips
from .planner import build_week


def save_plan(user):
    exercises = Exercise.objects.visible_to(user)
    tips, source = get_tips(user.profile)
    return Plan.objects.create(
        user=user, goal=user.profile.goal, tips=tips, source=source,
        week=build_week(user.profile, exercises),
    )


def mark_done(plan, number, effort):
    """Saves one workout. Marking the same day again only changes the effort."""
    day = plan.week[number]
    if not day["steps"]:
        raise ValueError("This is a rest day. Enjoy it.")
    log, _ = plan.logs.update_or_create(
        day=number, defaults={"effort": effort},
        create_defaults={
            "effort": effort, "minutes": day["minutes"], "date": timezone.localdate()},
    )
    return log
''')
    F, V, T = K.F, K.V, K.T
    o.replace(F, "import Exercise, Profile", "import Exercise, Profile, WorkoutLog")
    o.append(F, '''

class LogForm(forms.Form):
    day = forms.IntegerField(min_value=0, max_value=6)
    effort = forms.TypedChoiceField(choices=WorkoutLog.EFFORTS, coerce=int)
''')
    o.replace(V, "import ExerciseForm, ProfileForm, SignUpForm\nfrom .models import Exercise, Profile\nfrom .services.ai import get_tips\nfrom .services.planner import build_week, fits\n",
              "import ExerciseForm, LogForm, ProfileForm, SignUpForm\nfrom .models import Exercise, Profile, WorkoutLog\nfrom .services.planner import build_week, fits\nfrom .services.plans import mark_done, save_plan\n")
    o.replace(V, '''    exercises = list(Exercise.objects.visible_to(request.user))
    context = {
''', '''    if request.method == "POST":
        return redirect("plan_detail", pk=save_plan(request.user).pk)
    exercises = list(Exercise.objects.visible_to(request.user))
    context = {
''')
    o.replace(V, '''    if request.method == "POST":
        context["tips"], context["source"] = get_tips(profile)
''', "")
    o.append(V, '''

@login_required
def plan_list(request):
    plans = request.user.plans.prefetch_related("logs")
    return render(request, "fitness/plan_list.html", {"plans": plans})


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(request.user.plans, pk=pk)
    context = {"plan": plan, "days": plan.days(), "efforts": WorkoutLog.EFFORTS}
    return render(request, "fitness/plan_detail.html", context)


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(request.user.plans, pk=pk)
    if request.method == "POST":
        plan.delete()
        messages.success(request, "Plan deleted.")
        return redirect("plan_list")
    return render(request, "fitness/confirm_delete.html", {"object": plan})


@require_POST
@login_required
def log_save(request, pk):
    plan = get_object_or_404(request.user.plans, pk=pk)
    form = LogForm(request.POST)
    try:
        if not form.is_valid():
            raise ValueError("Please choose how it felt.")
        log = mark_done(plan, form.cleaned_data["day"], form.cleaned_data["effort"])
    except ValueError as error:
        messages.error(request, str(error))
    else:
        note = "Next time do less or skip an exercise." if log.effort == 3 else "Now rest a little."
        messages.success(request, f"Saved. {note}")
    return redirect("plan_detail", pk=plan.pk)


@require_POST
@login_required
def log_delete(request, pk):
    log = get_object_or_404(WorkoutLog, pk=pk, plan__user=request.user)
    log.delete()
    messages.success(request, "The mark is removed.")
    return redirect("plan_detail", pk=log.plan_id)
''')
    text = (o.root / V).read_text()
    line = next(l for l in text.splitlines() if l.startswith("from django.shortcuts"))
    o.replace(V, line + "\n", line + "\nfrom django.views.decorators.http import require_POST\n")
    K.url(o, "planner", '''
    path("plans/", views.plan_list, name="plan_list"),
    path("plans/<int:pk>/", views.plan_detail, name="plan_detail"),
    path("plans/<int:pk>/delete/", views.plan_delete, name="plan_delete"),
    path("plans/<int:pk>/log/", views.log_save, name="log_save"),
    path("logs/<int:pk>/delete/", views.log_delete, name="log_delete"),
''')
    P = T + "planner.html"
    o.replace(P, '''Get tips for my week</button>
''', '''Save this week with tips</button>
''')
    o.replace(P, '{% if tips %}{% include "fitness/_tips.html" %}{% endif %}\n', "")
    o.replace(P, '<h1 class="h3 mb-0">Your week</h1>', '<h1 class="h3 mb-0">A week for you</h1>')
    K.page(o, "plan_list.html", "My plans", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My plans</h1>
  <a class="btn btn-brand" href="{% url 'planner' %}">Make a week</a>
</div>
{% for plan in plans %}
<div class="card card-body mb-3">
  <h2 class="h5"><a href="{% url 'plan_detail' plan.pk %}">{{ plan }}</a></h2>
  <p class="mb-0">{{ plan.get_goal_display }}. Workouts done: {{ plan.logs.all|length }}</p>
</div>
{% empty %}
<p>No saved plans yet.</p>
{% endfor %}''')
    K.page(o, "plan_detail.html", "{{ plan }}", '''
<a href="{% url 'plan_list' %}">Back to my plans</a>
<div class="d-flex justify-content-between align-items-center my-3">
  <h1 class="h3 mb-0">{{ plan }}</h1>
  <a class="btn btn-outline-danger btn-sm" href="{% url 'plan_delete' plan.pk %}">Delete</a>
</div>
{% include "fitness/_tips.html" with tips=plan.tips source=plan.source %}
<div class="row g-3">
  {% for day in days %}
  <div class="col-md-6 col-lg-4">{% include "fitness/_day.html" %}</div>
  {% endfor %}
</div>
<p class="text-secondary mt-3">You may skip any exercise or any day. Doing less is always allowed.</p>''')
    o.replace(T + "_day.html", "    <!-- log -->\n", '''    {% if day.log %}
    <form method="post" action="{% url 'log_delete' day.log.pk %}" class="mt-2">
      {% csrf_token %}
      <span class="badge text-bg-success">Done: {{ day.log.get_effort_display|lower }}</span>
      <button class="btn btn-link btn-sm" type="submit">Undo</button>
    </form>
    {% elif plan and day.steps %}
    <form method="post" action="{% url 'log_save' plan.pk %}" class="mt-2 d-flex gap-2">
      {% csrf_token %}
      <input type="hidden" name="day" value="{{ day.number }}">
      <select class="form-select form-select-sm" name="effort" aria-label="How did it feel?">
        {% for value, label in efforts %}
        <option value="{{ value }}" {% if value == 2 %}selected{% endif %}>{{ label }}</option>
        {% endfor %}
      </select>
      <button class="btn btn-brand btn-sm" type="submit">Done</button>
    </form>
    {% endif %}
''')
    o.replace(T + "_day.html", '''Day {{ day.number|add:1 }}{% if day.steps %}''', '''Day {{ day.number|add:1 }}{% if day.date %}, {{ day.date|date:"D d M" }}{% endif %}{% if day.steps %}''')
    K.nav(o, "My week", "plan_list", "My plans")

LESSON = dict(
    title="Save plans and mark workouts",
    goal="Save a week with its tips, and let users note which workouts they did and how they felt.",
    outcomes=["Save a finished result as JSON", "Link a log to a plan", "Stop double rows in the database"],
    analogy="A plan is like a printed timetable. Even if the school changes the rules later, your printed copy stays the same. You tick each class with a pencil.",
    concepts=[("Snapshot", "A copy that does not change when the original changes."),
              ("UniqueConstraint", "A database rule: only one log for each day of a plan."),
              ("Effort", "How hard it felt. It helps the user to do less next time.")],
    code=[(K.S + "plans.py", "def save_plan", 7, "One function for the full job", ["Plan and tips are made on the server, not taken from the page.", "Pages and later the API use this same function."]),
          (K.S + "plans.py", "log, _ = plan.logs", 5, "Save once for each day", ["`update_or_create` finds the old log or makes a new one.", "`create_defaults` is used only for a new row."]),
          (K.M, "return [", 5, "Add dates and logs", ["`**day` copies all values of the saved day.", "The date is the start plus the day number."])],
    run=RUN, open=f"{HOST}/planner/",
    build=["Create the `Plan` and `WorkoutLog` models and migrate.", "Write `services/plans.py`.", "Change the button to Save this week with tips.", "Add the list, detail and delete pages.", "Add the Done and Undo buttons."],
    expected=["The saved plan shows real dates that start today", "Done shows a green badge with the effort", "Undo removes the mark"],
    mistakes=[("`no such table: fitness_plan`", "Run `makemigrations` and `migrate`."),
              ("Old plans change after a profile change", "Save the week as JSON. Do not build it again when you show it."),
              ("`UNIQUE constraint failed`", "Use `update_or_create`, not `create`.")],
    task=["Create models for plans and workout logs.", "Save the week, the tips and the start date.", "Let the user mark a workout with easy, just right or too hard.", "Allow only the owner to see a plan."],
    done=["A saved plan stays the same after a profile change", "A rest day cannot be marked"],
    extra="After two workouts marked too hard, suggest fewer minutes on the planner page.",
    quiz=[("Why do we save the week as JSON?", "It is a snapshot that stays the same."),
          ("What does UniqueConstraint do?", "It stops two logs for the same day of one plan."),
          ("What happens when a user skips a day?", "Nothing. Skipping is allowed, and the app does not complain.")])
