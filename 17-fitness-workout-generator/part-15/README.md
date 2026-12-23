# Part 15: Save plans and mark workouts

**Project:** AI Fitness Workout Generator | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save a week with its tips, and let users note which workouts they did and how they felt.

After this part you can:

- Save a finished result as JSON
- Link a log to a plan
- Stop double rows in the database

## The idea in simple words

A plan is like a printed timetable. Even if the school changes the rules later, your printed copy stays the same. You tick each class with a pencil.

- **Snapshot:** A copy that does not change when the original changes.
- **UniqueConstraint:** A database rule: only one log for each day of a plan.
- **Effort:** How hard it felt. It helps the user to do less next time.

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

Open http://127.0.0.1:8000/planner/ in your browser.

## Build it yourself, step by step

1. Create the `Plan` and `WorkoutLog` models and migrate.
2. Write `services/plans.py`.
3. Change the button to Save this week with tips.
4. Add the list, detail and delete pages.
5. Add the Done and Undo buttons.

## Files in this part

| File | Status |
|---|---|
| `fitness/forms.py` | changed |
| `fitness/migrations/0004_plan.py` | new |
| `fitness/models.py` | changed |
| `fitness/services/plans.py` | new |
| `fitness/templates/fitness/_day.html` | changed |
| `fitness/templates/fitness/base.html` | changed |
| `fitness/templates/fitness/plan_detail.html` | new |
| `fitness/templates/fitness/plan_list.html` | new |
| `fitness/templates/fitness/planner.html` | changed |
| `fitness/urls.py` | changed |
| `fitness/views.py` | changed |

## Code explained

### One function for the full job

`fitness/services/plans.py`

```python
def save_plan(user):
    exercises = Exercise.objects.visible_to(user)
    tips, source = get_tips(user.profile)
    return Plan.objects.create(
        user=user, goal=user.profile.goal, tips=tips, source=source,
        week=build_week(user.profile, exercises),
    )
```

- Plan and tips are made on the server, not taken from the page.
- Pages and later the API use this same function.

### Save once for each day

`fitness/services/plans.py`

```python
log, _ = plan.logs.update_or_create(
    day=number, defaults={"effort": effort},
    create_defaults={
        "effort": effort, "minutes": day["minutes"], "date": timezone.localdate()},
)
```

- `update_or_create` finds the old log or makes a new one.
- `create_defaults` is used only for a new row.

### Add dates and logs

`fitness/models.py`

```python
        return [label for key, label in self.LIMITS if key in self.avoid_for]


class Profile(models.Model):
    GOALS = [
```

- `**day` copies all values of the saved day.
- The date is the start plus the day number.

## Expected output

- The saved plan shows real dates that start today
- Done shows a green badge with the effort
- Undo removes the mark

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: fitness_plan` | Run `makemigrations` and `migrate`. |
| Old plans change after a profile change | Save the week as JSON. Do not build it again when you show it. |
| `UNIQUE constraint failed` | Use `update_or_create`, not `create`. |

## Quick quiz

1. Why do we save the week as JSON?

   <details><summary>Answer</summary>It is a snapshot that stays the same.</details>

2. What does UniqueConstraint do?

   <details><summary>Answer</summary>It stops two logs for the same day of one plan.</details>

3. What happens when a user skips a day?

   <details><summary>Answer</summary>Nothing. Skipping is allowed, and the app does not complain.</details>

---

Next: [Part 16](../part-16/README.md)
