# Part 09: Edit, delete and validation

**Project:** Online Skill Exchange | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and stop double names and very short descriptions.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Skill updated` shown on the next page.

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

Open http://127.0.0.1:8000/skills/ in your browser.

## Build it yourself, step by step

1. Add `clean_name` and `clean_description` to `SkillForm`.
2. Write the `skill_update` and `skill_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `exchange/forms.py` | changed |
| `exchange/templates/exchange/base.html` | changed |
| `exchange/templates/exchange/confirm_delete.html` | new |
| `exchange/templates/exchange/skill_detail.html` | changed |
| `exchange/urls.py` | changed |
| `exchange/views.py` | changed |

## Code explained

### Your own rule

`exchange/forms.py`

```python
def clean_name(self):
    name = " ".join(self.cleaned_data["name"].split())
    same = Skill.objects.filter(name__iexact=name).exclude(pk=self.instance.pk)
    if same.exists():
        raise forms.ValidationError("This skill is already in the list.")
    return name
```

- The name must be `clean_` plus the field name.
- `iexact` ignores capital letters, so `guitar` equals `Guitar`.
- Always return the cleaned value.

### Edit an existing skill

`exchange/views.py`

```python
def skill_update(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    form = SkillForm(request.POST or None, instance=skill)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Skill updated.")
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Edit skill"}
    return render(request, "exchange/form.html", context)
```

- `instance=skill` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`exchange/views.py`

```python
def skill_delete(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    if request.method == "POST":
        skill.delete()
        messages.success(request, "Skill deleted.")
        return redirect("skill_list")
    return render(request, "exchange/confirm_delete.html", {"object": skill})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- Adding `guitar` shows an error, because Guitar exists

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second skill | Pass `instance=skill` to the form. |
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
