# Part 12: A profile with limits

**Project:** AI Fitness Workout Generator | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Ask for goal, level, days, minutes, equipment and sore areas, so the plan can fit the person.

After this part you can:

- Connect one profile to one user
- Limit numbers in a form
- Ask only for data you really need

## The idea in simple words

A good tailor measures you before cutting the cloth. The profile is our measuring tape. We measure only what the plan needs.

- **OneToOneField:** One user has exactly one profile.
- **min_value and max_value:** The form refuses numbers outside this range.
- **Health data:** Information about the body. Collect little and keep it private.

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

Open http://127.0.0.1:8000/profile/edit/ in your browser.

## Build it yourself, step by step

1. Create the `Profile` model and migrate.
2. Write `ProfileForm` with ranges and checkbox lists.
3. Add the required safety checkbox.
4. Add the `profile_edit` and `profile` views and URLs.
5. Create `profile.html`.
6. Do not show profiles in the admin panel. They hold health data.

## Files in this part

| File | Status |
|---|---|
| `fitness/forms.py` | changed |
| `fitness/migrations/0003_profile.py` | new |
| `fitness/models.py` | changed |
| `fitness/templates/fitness/base.html` | changed |
| `fitness/templates/fitness/profile.html` | new |
| `fitness/urls.py` | changed |
| `fitness/views.py` | changed |

## Code explained

### What the plan needs

`fitness/models.py`

```python
goal = models.CharField(max_length=20, choices=GOALS, default="general")
level = models.PositiveSmallIntegerField(choices=Exercise.LEVELS, default=1)
days = models.PositiveSmallIntegerField("Days per week", default=3)
minutes = models.PositiveSmallIntegerField("Minutes per day", default=20)
equipment = models.JSONField(default=list, blank=True)
limits = models.JSONField(default=list, blank=True)
low_impact = models.BooleanField(default=True)
```

- There is no field for weight or body size.
- `equipment` and `limits` are lists.

### Safe ranges

`fitness/forms.py`

```python
days = forms.IntegerField(
    label="Days per week", min_value=2, max_value=6, initial=3,
    help_text="2 to 6. There is always at least one rest day.")
minutes = forms.IntegerField(
    label="Minutes per day", min_value=10, max_value=45, initial=20,
    help_text="10 to 45, with warm-up and cool-down. Short is fine.")
```

- At most 6 days, so there is always a rest day.
- The same check runs in the browser and on the server.

### A safety question

`fitness/forms.py`

```python
is_ready = forms.BooleanField(
    label="I feel well enough to exercise, or a doctor said it is okay",
    error_messages={"required": "Please talk to a doctor first."})
```

- A required checkbox must be ticked every time.
- Without it the form shows a clear message.

## Expected output

- The form shows goals, days, minutes and sore areas
- 7 days or 90 minutes shows an error
- Without the safety tick the profile is not saved

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed: user_id` | Start with `Profile(user=request.user)`. |
| The equipment list is not saved | Add the field name to `fields` in `Meta`. |
| `User has no profile` | Use `Profile.objects.filter(user=...).first()`. |

## Quick quiz

1. Why is 6 the highest number of days?

   <details><summary>Answer</summary>The body needs at least one rest day each week.</details>

2. Why do we not ask for body weight?

   <details><summary>Answer</summary>The plan does not need it. Ask only for data you use.</details>

3. What does OneToOneField mean?

   <details><summary>Answer</summary>One user has exactly one profile.</details>

---

Next: [Part 13](../part-13/README.md)
