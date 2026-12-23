# Part 12: Reminders with date and time

**Project:** Pet Care Assistant | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let users add reminders for vaccines, food and baths, once or again and again.

After this part you can:

- Use a date and time field
- Connect a second model to a pet
- Understand time zones in Django

## The idea in simple words

A reminder is like an alarm on your phone. You choose the time, give it a name, and decide if it should ring again tomorrow.

- **DateTimeField:** Stores a day and a time together.
- **Time zone:** Django saves the time in UTC and shows it in Indian time, because of `TIME_ZONE`.
- **Aware time:** A time that knows its time zone. Django needs this kind.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/pets/ in your browser.

## Build it yourself, step by step

1. Create `Kind`, `Repeat` and `Reminder` in `models.py` and migrate.
2. Write `ReminderForm` with a future-time check.
3. Write the add and delete views and their URLs.
4. Show the reminders on the pet page.
5. Add sample reminders to `seed_demo.py` and run it.

## Files in this part

| File | Status |
|---|---|
| `pets/admin.py` | changed |
| `pets/forms.py` | changed |
| `pets/management/commands/seed_demo.py` | changed |
| `pets/migrations/0003_reminder.py` | new |
| `pets/models.py` | changed |
| `pets/templates/pets/pet_detail.html` | changed |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |

## Code explained

### The Reminder table

`pets/models.py`

```python
class Reminder(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="reminders")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    title = models.CharField(max_length=80, help_text="Example: Rabies vaccine")
    due_at = models.DateTimeField("date and time")
    repeat = models.CharField(max_length=10, choices=Repeat.choices, default=Repeat.NONE)
```

- One pet can have many reminders.
- `repeat` is a choice, such as Every day.

### A calendar with a clock

`pets/forms.py`

```python
class ReminderForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["kind", "title", "due_at", "repeat"]
        widgets = {
            "due_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }
```

- `datetime-local` opens the date and time picker of the browser.
- The format must be exactly the one the browser needs.

### Add a reminder to a pet

`pets/views.py`

```python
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
```

- Only the owner finds the pet here.
- `initial` fills the time box with one hour from now.

## Expected output

- Each sample pet has one or two reminders
- Your own pet has an Add a reminder button
- A time in the past is not accepted

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `received a naive datetime` | Use `timezone.now()`, not `datetime.now()`. |
| The time box is empty | Set `format="%Y-%m-%dT%H:%M"` in the widget. |
| The time is 5 hours 30 minutes wrong | Check `TIME_ZONE = 'Asia/Kolkata'` in settings. |

## Quick quiz

1. What does a DateTimeField store?

   <details><summary>Answer</summary>A date and a time together.</details>

2. In which time zone does Django save times?

   <details><summary>Answer</summary>UTC.</details>

3. Which function gives the current time in Django?

   <details><summary>Answer</summary>timezone.now()</details>

---

Next: [Part 13](../part-13/README.md)
