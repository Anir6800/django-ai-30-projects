# Part 12: Diet and allergy settings

**Project:** AI Food Recipe Finder | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let each user save a diet, allergies and food that is always at home.

After this part you can:

- Make a one-to-one table for each user
- Show many choices as checkboxes
- Save a list in a JSONField

## The idea in simple words

A good family cook remembers that Dadi eats no onion and Rohan cannot eat peanuts. You tell the cook once, not at every meal. This page is the cook's memory.

- **OneToOneField:** One user has exactly one food profile.
- **JSONField:** One column that can keep a Python list, such as the allergies.
- **get_or_create:** Opens the profile, or makes an empty one on the first visit.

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

Open http://127.0.0.1:8000/kitchen/ in your browser.

## Build it yourself, step by step

1. Add the `ALLERGIES` list and the `FoodProfile` model, then migrate.
2. Write `FoodProfileForm` with checkboxes.
3. Write the `kitchen` view and URL.
4. Create `kitchen.html` with a food safety note.
5. Add My kitchen to the menu for logged-in users.

## Files in this part

| File | Status |
|---|---|
| `recipes/admin.py` | changed |
| `recipes/forms.py` | changed |
| `recipes/migrations/0003_food_profile.py` | new |
| `recipes/models.py` | changed |
| `recipes/templates/recipes/base.html` | changed |
| `recipes/templates/recipes/kitchen.html` | new |
| `recipes/urls.py` | changed |
| `recipes/views.py` | changed |

## Code explained

### One profile per user

`recipes/models.py`

```python
class FoodProfile(models.Model):
    """One user's diet, allergies and food that is always at home."""
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="food_profile"
    )
    diet = models.CharField(max_length=10, choices=DIETS, default="nonveg")
    allergies = models.JSONField(default=list, blank=True)
    staples = models.CharField(
```

- `OneToOneField` stops a second profile for the same user.
- `default=list` starts with no allergies.

### Checkboxes

`recipes/forms.py`

```python
class FoodProfileForm(BootstrapMixin, forms.ModelForm):
    allergies = forms.MultipleChoiceField(
        choices=ALLERGIES, required=False, widget=forms.CheckboxSelectMultiple,
        help_text="Recipes with these foods will be hidden.",
    )

    class Meta:
        model = FoodProfile
        fields = ["diet", "allergies", "staples"]
```

- `MultipleChoiceField` accepts many answers.
- `required=False`, because many people have no allergy.

### One view for show and save

`recipes/views.py`

```python
def kitchen(request):
    profile, created = FoodProfile.objects.get_or_create(owner=request.user)
    form = FoodProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your kitchen settings are saved.")
        return redirect("kitchen")
    return render(request, "recipes/kitchen.html", {"form": form, "profile": profile})
```

- The profile always belongs to `request.user`.
- There is no number in the address, so nobody can try another user's page.

## Expected output

- The page shows a diet list, nine allergy checkboxes and staples
- After Save, your choices are still ticked
- Every user has separate settings

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `UNIQUE constraint failed` | Use `get_or_create`, not `create`, for the profile. |
| The form is refused when no box is ticked | Set `required=False` for allergies. |
| The checkboxes look very wide | Do not add `form-control` to checkboxes. See `BootstrapMixin`. |

## Quick quiz

1. When do we use OneToOneField?

   <details><summary>Answer</summary>When one row belongs to exactly one other row, such as one profile per user.</details>

2. Why is allergies a JSONField?

   <details><summary>Answer</summary>It must keep a list with zero, one or many items.</details>

3. Can this app promise that a recipe is safe?

   <details><summary>Answer</summary>No. Users must still read food labels.</details>

---

Next: [Part 13](../part-13/README.md)
