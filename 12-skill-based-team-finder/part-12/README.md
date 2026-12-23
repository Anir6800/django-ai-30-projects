# Part 12: Student profiles

**Project:** Skill-Based Team Finder | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let each student save skills, interests and free days, and choose if others can find them.

After this part you can:

- Connect one profile to one user
- Save checkbox lists in a JSONField
- Ask before showing personal details

## The idea in simple words

A profile is like the card on a hostel notice board: name, what you are good at and when you are free. You decide whether to pin it up, and you do not write your phone number on it.

- **OneToOneField:** One user has exactly one profile.
- **JSONField:** One column that can keep a Python list, such as free days.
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
2. Write `ProfileForm` with three checkbox lists.
3. Add the `profile_edit` and `profile` views and URLs.
4. Create `profile.html` and `_person.html`.
5. Add 8 invented students to `seed_demo`.

## Files in this part

| File | Status |
|---|---|
| `teams/admin.py` | changed |
| `teams/forms.py` | changed |
| `teams/management/commands/seed_demo.py` | changed |
| `teams/migrations/0003_profile.py` | new |
| `teams/models.py` | changed |
| `teams/templates/teams/_person.html` | new |
| `teams/templates/teams/base.html` | changed |
| `teams/templates/teams/profile.html` | new |
| `teams/urls.py` | changed |
| `teams/views.py` | changed |

## Code explained

### Checkbox lists

`teams/forms.py`

```python
class ProfileForm(BootstrapMixin, forms.ModelForm):
    interests = forms.MultipleChoiceField(
        choices=ProjectIdea.TOPICS, widget=forms.CheckboxSelectMultiple)
    free_days = forms.MultipleChoiceField(
        choices=Profile.DAYS, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Profile
        fields = ["name", "course", "about", "skills", "interests", "free_days",
                  "contact", "is_open"]
```

- `MultipleChoiceField` returns a list of ticked keys.
- Wrong keys are refused automatically.

### One page for new and old profiles

`teams/views.py`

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
    context = {"form": form, "heading": "My profile",
```

- `first()` returns None when there is no profile yet.
- The user always comes from the login.

### Private by default

`teams/models.py`

```python
contact = models.CharField(
    max_length=120, help_text="Email or phone. Only teammates can see it.",
)
is_open = models.BooleanField(
    "Show my profile to students who look for a team", default=False
)
```

- `default=False` hides new profiles.
- The contact is shown only to teammates later.

## Expected output

- The form shows checkboxes for skills, interests and days
- Your profile page shows badges for your skills
- The page says if your profile is hidden or can be found

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `RelatedObjectDoesNotExist: User has no profile` | Use `Profile.objects.filter(user=...).first()`. |
| The skills are empty after saving | Call `form.save_m2m()` after `profile.save()`. |
| A list is saved as text | Use `JSONField(default=list)` and `MultipleChoiceField`. |

## Quick quiz

1. Which field connects one user with one profile?

   <details><summary>Answer</summary>OneToOneField</details>

2. Why is is_open False at the start?

   <details><summary>Answer</summary>The student must agree before others can find the profile.</details>

3. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

---

Next: [Part 13](../part-13/README.md)
