# Part 09: Edit, delete and validation

**Project:** Skill-Based Team Finder | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that every idea is clear and small enough to finish.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Idea updated` shown on the next page.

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

Open http://127.0.0.1:8000/ideas/ in your browser.

## Build it yourself, step by step

1. Add `clean_summary` and `clean_skills` to `IdeaForm`.
2. Write the `idea_update` and `idea_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `teams/forms.py` | changed |
| `teams/templates/teams/base.html` | changed |
| `teams/templates/teams/confirm_delete.html` | new |
| `teams/templates/teams/idea_detail.html` | changed |
| `teams/urls.py` | changed |
| `teams/views.py` | changed |

## Code explained

### Your own rules

`teams/forms.py`

```python
def clean_summary(self):
    text = self.cleaned_data["summary"].strip()
    if len(text) < 40:
        raise forms.ValidationError("Please write at least 40 characters.")
    return text

def clean_skills(self):
    skills = self.cleaned_data["skills"]
    if len(skills) > 8:
        raise forms.ValidationError("Choose 8 skills or fewer.")
    return skills
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing idea

`teams/views.py`

```python
def idea_update(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk)
    form = IdeaForm(request.POST or None, instance=idea)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Idea updated.")
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Edit project idea"}
```

- `instance=idea` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`teams/views.py`

```python
def idea_delete(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk)
    if request.method == "POST":
        idea.delete()
        messages.success(request, "Idea deleted.")
        return redirect("idea_list")
    return render(request, "teams/confirm_delete.html", {"object": idea})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A short summary shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second project idea | Pass `instance=idea` to the form. |
| Field becomes empty after saving | Your `clean_` method must return the value. |
| Deleting works from a plain link | Only delete inside `if request.method == "POST"`. |

## Quick quiz

1. What does CRUD mean?

   <details><summary>Answer</summary>Create, Read, Update, Delete.</details>

2. What does instance= do in a form?

   <details><summary>Answer</summary>It connects the form to an existing row.</details>

3. Why delete only with POST?

   <details><summary>Answer</summary>So a simple link or a web crawler cannot delete data.</details>

---

Next: [Part 10](../part-10/README.md)
