import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, F, S = "pets/models.py", "pets/views.py", "pets/forms.py", "pets/management/commands/seed_demo.py"
    o.append(M, '''

class Kind(models.TextChoices):
    FOOD = "food", "Food"
    VACCINE = "vaccine", "Vaccine"
    BATH = "bath", "Bath"
    WALK = "walk", "Walk or play"
    CLEANING = "cleaning", "Cleaning"
    VET = "vet", "Vet visit"


class Repeat(models.TextChoices):
    NONE = "none", "Only once"
    DAILY = "daily", "Every day"
    WEEKLY = "weekly", "Every week"
    MONTHLY = "monthly", "Every month"
    YEARLY = "yearly", "Every year"


class Reminder(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="reminders")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    title = models.CharField(max_length=80, help_text="Example: Rabies vaccine")
    due_at = models.DateTimeField("date and time")
    repeat = models.CharField(max_length=10, choices=Repeat.choices, default=Repeat.NONE)

    class Meta:
        ordering = ["due_at", "id"]

    def __str__(self):
        return f"{self.title} for {self.pet}"
''')
    o.migration("reminder")
    o.replace(F, "from .models import Pet\n", "from .models import Pet, Reminder\n")
    o.append(F, '''

class ReminderForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["kind", "title", "due_at", "repeat"]
        widgets = {
            "due_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def clean_due_at(self):
        due_at = self.cleaned_data["due_at"]
        if due_at < timezone.now():
            raise forms.ValidationError("Please choose a time in the future.")
        return due_at
''')
    o.replace(V, "import PetForm, SignUpForm\nfrom .models import Pet\n", "import PetForm, ReminderForm, SignUpForm\nfrom .models import Pet, Reminder\n")
    o.replace(V, "from django.contrib import messages\n", "from datetime import timedelta\n\nfrom django.contrib import messages\n")
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.utils import timezone\nfrom django.views.decorators.http import require_POST\n")
    o.append(V, '''

@login_required
def reminder_create(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    in_one_hour = timezone.localtime() + timedelta(hours=1)
    form = ReminderForm(request.POST or None, initial={"due_at": in_one_hour})
    if request.method == "POST" and form.is_valid():
        reminder = form.save(commit=False)
        reminder.pet = pet
        reminder.save()
        messages.success(request, "Reminder added.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": f"Remind me about {pet}"}
    return render(request, "pets/form.html", context)


@login_required
@require_POST
def reminder_delete(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, pet__owner=request.user)
    reminder.delete()
    messages.success(request, "Reminder deleted.")
    return redirect("pet_detail", pk=reminder.pet_id)
''')
    o.replace("pets/urls.py", '''name="pet_delete"),
''', '''name="pet_delete"),
    path("pets/<int:pk>/reminders/add/", views.reminder_create, name="reminder_create"),
    path("reminders/<int:pk>/delete/", views.reminder_delete, name="reminder_delete"),
''')
    o.replace("@T@pet_detail.html", '''    {% endif %}
  </div>
</div>
{% endblock %}''', '''    {% endif %}
  </div>
</div>
<div class="card card-body mt-3">
  <div class="d-flex justify-content-between mb-2">
    <h2 class="h5 mb-0">Reminders</h2>
    {% if pet.owner == user %}
    <a class="btn btn-brand btn-sm" href="{% url 'reminder_create' pet.pk %}">Add a reminder</a>
    {% endif %}
  </div>
  {% for reminder in pet.reminders.all %}
  <div class="d-flex justify-content-between align-items-center border-top py-2">
    <span>
      <strong>{{ reminder.title }}</strong><br>
      <small class="text-secondary">
        {{ reminder.get_kind_display }} | {{ reminder.due_at|date:"d M Y, h:i A" }} | {{ reminder.get_repeat_display }}
      </small>
    </span>
    {% if pet.owner == user %}
    <form method="post" action="{% url 'reminder_delete' reminder.pk %}">
      {% csrf_token %}
      <button class="btn btn-outline-danger btn-sm">Delete</button>
    </form>
    {% endif %}
  </div>
  {% empty %}
  <p class="mb-0">No reminders yet.</p>
  {% endfor %}
</div>
{% endblock %}''')
    o.replace(S, "from pets.models import Pet\n", "from pets.models import Pet, Reminder\n")
    o.replace(S, '''

class Command(BaseCommand):''', '''
# pet, kind, title, days from today, hour, repeat
REMINDERS = [
    ("Bruno", "food", "Evening meal", 0, 19, "daily"),
    ("Bruno", "vaccine", "Rabies vaccine", 25, 11, "yearly"),
    ("Kitty", "cleaning", "Change the litter", 1, 8, "daily"),
    ("Mithu", "cleaning", "Clean the cage", 3, 10, "weekly"),
    ("Snowy", "food", "Buy fresh hay", 5, 17, "weekly"),
    ("Goldie", "cleaning", "Change part of the water", 2, 9, "weekly"),
    ("Simba", "vaccine", "Next puppy vaccine", 9, 11, "none"),
    ("Simba", "bath", "Bath with dog shampoo", 14, 12, "monthly"),
]


def add_reminders(today):
    """New dates every time, so the sample data never looks old."""
    Reminder.objects.filter(pet__owner=None).delete()
    for name, kind, title, days, hour, repeat in REMINDERS:
        due_at = datetime.combine(today + timedelta(days=days), time(hour))
        Reminder.objects.create(
            pet=Pet.objects.get(name=name, owner=None), kind=kind, title=title,
            due_at=timezone.make_aware(due_at), repeat=repeat)


class Command(BaseCommand):''')
    o.replace(S, "from datetime import timedelta\n", "from datetime import datetime, time, timedelta\n")
    o.replace(S, '''        kinds =''', '''        add_reminders(today)
        kinds =''')
    o.replace("pets/admin.py", "import Pet\n", "import Pet, Reminder\n")
    o.append("pets/admin.py", '''

@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ["title", "pet", "kind", "due_at", "repeat"]
    list_filter = ["kind", "repeat"]
''')

LESSON = k.t(dict(
    title="Reminders with date and time",
    goal="Let users add reminders for vaccines, food and baths, once or again and again.",
    outcomes=["Use a date and time field", "Connect a second model to a pet", "Understand time zones in Django"],
    analogy="A reminder is like an alarm on your phone. You choose the time, give it a name, and decide if it should ring again tomorrow.",
    concepts=[("DateTimeField", "Stores a day and a time together."),
              ("Time zone", "Django saves the time in UTC and shows it in Indian time, because of `TIME_ZONE`."),
              ("Aware time", "A time that knows its time zone. Django needs this kind.")],
    code=[("pets/models.py", "class Reminder", 6, "The Reminder table", ["One pet can have many reminders.", "`repeat` is a choice, such as Every day."]),
          ("pets/forms.py", "class ReminderForm", 8, "A calendar with a clock", ["`datetime-local` opens the date and time picker of the browser.", "The format must be exactly the one the browser needs."]),
          ("pets/views.py", "def reminder_create", 13, "Add a reminder to a pet", ["Only the owner finds the pet here.", "`initial` fills the time box with one hour from now."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/pets/",
    build=["Create `Kind`, `Repeat` and `Reminder` in `models.py` and migrate.", "Write `ReminderForm` with a future-time check.", "Write the add and delete views and their URLs.", "Show the reminders on the pet page.", "Add sample reminders to `seed_demo.py` and run it."],
    expected=["Each sample pet has one or two reminders", "Your own pet has an Add a reminder button", "A time in the past is not accepted"],
    mistakes=[("`received a naive datetime`", "Use `timezone.now()`, not `datetime.now()`."),
              ("The time box is empty", "Set `format=\"%Y-%m-%dT%H:%M\"` in the widget."),
              ("The time is 5 hours 30 minutes wrong", "Check `TIME_ZONE = 'Asia/Kolkata'` in settings.")],
    task=["Create a Reminder model with kind, date, time and repeat.", "Create a form with a date and time picker.", "Show all reminders on the pet page.", "Refuse a time in the past."],
    done=["You can add a daily food reminder", "Another user cannot add a reminder to your pet"],
    extra="Add an edit page for reminders.",
    quiz=[("What does a DateTimeField store?", "A date and a time together."),
          ("In which time zone does Django save times?", "UTC."),
          ("Which function gives the current time in Django?", "timezone.now()")]))
