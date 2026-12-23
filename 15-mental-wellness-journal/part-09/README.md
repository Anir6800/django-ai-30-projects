# Part 09: Edit, delete and validation

**Project:** Mental Wellness Journal | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and stop dates that are in the future.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Entry updated` shown on the next page.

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

Open http://127.0.0.1:8000/entries/ in your browser.

## Build it yourself, step by step

1. Add `clean_date` to `EntryForm`.
2. Write the `entry_update` and `entry_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `journal/forms.py` | changed |
| `journal/templates/journal/base.html` | changed |
| `journal/templates/journal/confirm_delete.html` | new |
| `journal/templates/journal/entry_detail.html` | changed |
| `journal/urls.py` | changed |
| `journal/views.py` | changed |

## Code explained

### Your own rule

`journal/forms.py`

```python
def clean_date(self):
    date = self.cleaned_data["date"]
    if date > timezone.localdate():
        raise forms.ValidationError("This day is in the future. Choose an earlier day.")
    return date
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing entry

`journal/views.py`

```python
def entry_update(request, pk):
    entry = get_object_or_404(Entry, pk=pk)
    form = EntryForm(request.POST or None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Entry updated.")
        return redirect("entry_detail", pk=entry.pk)
    context = {"form": form, "heading": "Edit entry"}
    return render(request, "journal/form.html", context)
```

- `instance=entry` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`journal/views.py`

```python
def entry_delete(request, pk):
    entry = get_object_or_404(Entry, pk=pk)
    if request.method == "POST":
        entry.delete()
        messages.success(request, "Entry deleted.")
        return redirect("entry_list")
    return render(request, "journal/confirm_delete.html", {"object": entry})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- Tomorrow's date shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second entry | Pass `instance=entry` to the form. |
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
