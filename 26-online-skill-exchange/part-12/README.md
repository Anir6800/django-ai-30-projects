# Part 12: Profiles: teach and learn

**Project:** Online Skill Exchange | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let each student list what they can teach, what they want to learn and when they are free.

After this part you can:

- Connect one profile to one user
- Use two many-to-many links to the same table
- Check two fields together in a form

## The idea in simple words

A profile is like a card with two sides. The front says what you can give. The back says what you need. A good swap partner has the opposite card.

- **OneToOneField:** One user has exactly one profile.
- **related_name:** The name for the way back: `skill.teachers` and `skill.learners`.
- **Consent:** The person agrees first. Here the profile is hidden until the box is ticked.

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
2. Write `ProfileForm` with checkbox lists.
3. Add the `clean` rule.
4. Add the `profile_edit` and `profile` views and URLs.
5. Create `profile.html` and `_person.html`.
6. Add 8 invented students to `seed_demo`.

## Files in this part

| File | Status |
|---|---|
| `exchange/admin.py` | changed |
| `exchange/forms.py` | changed |
| `exchange/management/commands/seed_demo.py` | changed |
| `exchange/migrations/0003_profile.py` | new |
| `exchange/models.py` | changed |
| `exchange/templates/exchange/_person.html` | new |
| `exchange/templates/exchange/base.html` | changed |
| `exchange/templates/exchange/profile.html` | new |
| `exchange/urls.py` | changed |
| `exchange/views.py` | changed |

## Code explained

### Two links to one table

`exchange/models.py`

```python
teaches = models.ManyToManyField(
    Skill, related_name="teachers", verbose_name="I can teach")
learns = models.ManyToManyField(
    Skill, related_name="learners", verbose_name="I want to learn")
free_times = models.JSONField(default=list)
is_open = models.BooleanField("Show my profile to other students", default=False)
```

- Both fields point to Skill.
- Different `related_name` values stop a name clash.
- `default=False` hides new profiles.

### Check two fields together

`exchange/forms.py`

```python
def clean(self):
    data = super().clean()
    both = set(data.get("teaches", [])) & set(data.get("learns", []))
    if both:
        names = ", ".join(sorted(skill.name for skill in both))
        raise forms.ValidationError(f"You cannot teach and learn the same: {names}.")
    return data
```

- `clean` runs after all single fields.
- `&` finds skills that are ticked in both lists.

### One page for new and old profiles

`exchange/views.py`

```python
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
```

- `first()` returns None when there is no profile yet.
- The user always comes from the login.

## Expected output

- The form shows checkboxes for teaching, learning and free times
- Your profile page shows green and blue badges
- Ticking the same skill on both sides shows an error

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Reverse accessor clashes` | Give each link to Skill its own `related_name`. |
| The skills are empty after saving | Call `form.save_m2m()` after `profile.save()`. |
| `User has no profile` | Use `Profile.objects.filter(user=...).first()`. |

## Quick quiz

1. Why do we need two different related_name values?

   <details><summary>Answer</summary>Both links point to Skill, so the ways back need different names.</details>

2. Which method checks two fields together?

   <details><summary>Answer</summary>clean()</details>

3. Why is is_open False at the start?

   <details><summary>Answer</summary>The student must agree before others can find the profile.</details>

---

Next: [Part 13](../part-13/README.md)
