import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V = "pets/models.py", "pets/views.py"
    o.write("pets/services/__init__.py", "")
    o.write("pets/services/schedule.py", '''
"""Decides what is due now and calculates the next date of a repeating reminder."""
import calendar
from datetime import timedelta

from django.utils import timezone

GROUPS = ["Overdue", "Today", "Next 7 days", "Later"]


def group_name(due_at, now):
    """Which part of the to-do list a reminder belongs to."""
    if due_at < now:
        return "Overdue"
    days = (timezone.localtime(due_at).date() - timezone.localtime(now).date()).days
    if days == 0:
        return "Today"
    return "Next 7 days" if days <= 7 else "Later"


def add_months(moment, months):
    """31 January plus 1 month is 28 or 29 February, the last day of the short month."""
    index = moment.month - 1 + months
    year, month = moment.year + index // 12, index % 12 + 1
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)


def step_forward(start, repeat, count):
    if repeat == "daily":
        return start + timedelta(days=count)
    if repeat == "weekly":
        return start + timedelta(weeks=count)
    return add_months(start, count if repeat == "monthly" else 12 * count)


def next_due(start, repeat, after):
    """The first date of the series that comes after the given time.

    We always count from the start. So 31 January, 28 February, 31 March stays correct.
    """
    start, count = timezone.localtime(start), 1
    while step_forward(start, repeat, count) <= after:
        count += 1
    return step_forward(start, repeat, count)


def complete(reminder, now):
    """Marks the work as done. A repeating reminder moves to its next date."""
    if reminder.repeat == "none":
        reminder.done = True
    else:
        start = reminder.start_at or reminder.due_at
        reminder.due_at = next_due(start, reminder.repeat, max(now, reminder.due_at))
    reminder.save()


def group_reminders(reminders, now):
    """[("Overdue", [...]), ("Today", [...]), ...] without empty groups."""
    groups = {name: [] for name in GROUPS}
    for reminder in reminders:
        groups[group_name(reminder.due_at, now)].append(reminder)
    return [(name, items) for name, items in groups.items() if items]
''')
    o.replace(M, '''    repeat = models.CharField(max_length=10, choices=Repeat.choices, default=Repeat.NONE)
''', '''    repeat = models.CharField(max_length=10, choices=Repeat.choices, default=Repeat.NONE)
    start_at = models.DateTimeField(null=True, editable=False)  # the first date never changes
    done = models.BooleanField(default=False)
''')
    o.replace(M, '''        return f"{self.title} for {self.pet}"
''', '''        return f"{self.title} for {self.pet}"

    def save(self, *args, **kwargs):
        self.start_at = self.start_at or self.due_at
        super().save(*args, **kwargs)

    @property
    def group(self):
        return "Done" if self.done else group_name(self.due_at, timezone.now())
''')
    o.replace(M, "from django.utils import timezone\n", "from django.utils import timezone\n\nfrom .services.schedule import group_name\n")
    o.migration("reminder_done")
    o.replace(V, "from .models import Pet, Reminder\n", "from .models import Pet, Reminder\nfrom .services.schedule import complete, group_reminders\n")
    o.append(V, '''

@login_required
def reminder_list(request):
    reminders = Reminder.objects.filter(pet__owner=request.user, done=False).select_related("pet")
    return render(request, "pets/reminder_list.html", {
        "groups": group_reminders(reminders, timezone.now()),
    })


@login_required
@require_POST
def reminder_done(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, pet__owner=request.user, done=False)
    complete(reminder, timezone.now())
    text = f"Well done! {reminder.title} is finished."
    if not reminder.done:
        text += f" Next time: {timezone.localtime(reminder.due_at):%d %b %Y, %I:%M %p}."
    messages.success(request, text)
    return redirect("reminder_list")
''')
    o.replace("pets/urls.py", '''    path("reminders/<int:pk>/delete/"''', '''    path("reminders/", views.reminder_list, name="reminder_list"),
    path("reminders/<int:pk>/done/", views.reminder_done, name="reminder_done"),
    path("reminders/<int:pk>/delete/"''')
    o.write("@T@_group_badge.html", '''
<span class="badge {% if name == 'Overdue' %}text-bg-danger{% elif name == 'Today' %}text-bg-warning{% else %}text-bg-secondary{% endif %}">{{ name }}</span>
''')
    o.page("reminder_list", "Reminders", '''
<h1 class="h3">My reminders</h1>
{% for name, reminders in groups %}
<div class="card card-body mb-3">
  <h2 class="h6">{% include "pets/_group_badge.html" %} {{ reminders|length }}</h2>
  {% for reminder in reminders %}
  <div class="d-flex justify-content-between align-items-center border-top py-2">
    <span>
      <strong>{{ reminder.title }}</strong> for <a href="{% url 'pet_detail' reminder.pet.pk %}">{{ reminder.pet }}</a><br>
      <small class="text-secondary">
        {{ reminder.get_kind_display }} | {{ reminder.due_at|date:"d M Y, h:i A" }} | {{ reminder.get_repeat_display }}
      </small>
    </span>
    <form method="post" action="{% url 'reminder_done' reminder.pk %}">
      {% csrf_token %}
      <button class="btn btn-brand btn-sm">Done</button>
    </form>
  </div>
  {% endfor %}
</div>
{% empty %}
<p>Nothing to do. <a href="{% url 'pet_list' %}">Open one of your pets</a> and add a reminder.</p>
{% endfor %}''')
    o.replace("@T@pet_detail.html", '''      <strong>{{ reminder.title }}</strong><br>''', '''      <strong>{{ reminder.title }}</strong> {% include "pets/_group_badge.html" with name=reminder.group %}<br>''')
    o.replace("@T@base.html", '''">Pets</a></li>
''', '''">Pets</a></li>
          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'reminder_list' %}">Reminders</a></li>
          {% endif %}
''')

LESSON = k.t(dict(
    title="Main logic: overdue and next date",
    goal="Sort reminders into Overdue, Today and Later, and calculate the next date when the work is done.",
    outcomes=["Compare dates and times", "Calculate daily, weekly, monthly and yearly dates", "Handle short months correctly"],
    analogy="Think of a house help who checks the wall calendar each morning: this is late, this is for today, this can wait. After each job, the next date is written down.",
    concepts=[("Overdue", "The due time is over and the work is not done."),
              ("Series", "Dates that repeat, for example every month from the same start."),
              ("Edge case", "A rare situation that breaks simple code, such as 31 January plus one month.")],
    code=[("pets/services/schedule.py", "def group_name", 8, "Late, today or later?", ["`<` compares two times.", "We use the Indian date to decide what `today` means."]),
          ("pets/services/schedule.py", "def add_months", 6, "Add months safely", ["`//` and `%` move into the next year when needed.", "`min` takes the last day when the month is short."]),
          ("pets/services/schedule.py", "def complete", 8, "Mark as done", ["A one-time reminder is finished.", "A repeating reminder moves to a later date."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/reminders/",
    build=["Add `start_at` and `done` to `Reminder` and migrate.", "Write `services/schedule.py`.", "Create the My reminders page with groups.", "Add a Done button that uses POST.", "Show a coloured badge on the pet page."],
    expected=["Reminders are in groups: Overdue, Today, Next 7 days, Later", "Done on a daily reminder moves it to the next day", "Done on a one-time reminder removes it from the list"],
    mistakes=[("`day is out of range for month`", "31 February does not exist. Use `add_months`."),
              ("A monthly reminder moves from 31 to 28 for ever", "Always count from `start_at`, not from the last date."),
              ("After a holiday, Done must be pressed many times", "Jump to the first date after now, as `next_due` does.")],
    task=["Write a function that decides the group of a reminder.", "Write add_months and test it with 31 January.", "Calculate the next date of a repeating reminder.", "Show the groups on one page with Done buttons."],
    done=["31 January plus 1 month gives 28 or 29 February", "A daily reminder that is 5 days late moves to a future time with one click"],
    extra="Add Every 3 months as a new repeat choice.",
    quiz=[("What is 31 March plus one month?", "30 April, because April has 30 days."),
          ("Why do we keep start_at?", "To count every date from the same first day."),
          ("What happens to a one-time reminder after Done?", "It is marked as done and leaves the list.")]))
