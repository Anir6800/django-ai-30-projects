# Part 09: Edit, delete and validation

**Project:** AI Grammar and Tone Rewriter | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and refuse texts under 3 words.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Draft updated` shown on the next page.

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

Open http://127.0.0.1:8000/drafts/ in your browser.

## Build it yourself, step by step

1. Add `clean_text` to `DraftForm`.
2. Write the `draft_update` and `draft_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `writer/forms.py` | changed |
| `writer/templates/writer/base.html` | changed |
| `writer/templates/writer/confirm_delete.html` | new |
| `writer/templates/writer/draft_detail.html` | changed |
| `writer/urls.py` | changed |
| `writer/views.py` | changed |

## Code explained

### Your own rule

`writer/forms.py`

```python
def clean_text(self):
    text = self.cleaned_data["text"].strip()
    if len(text.split()) < 3:
        raise forms.ValidationError("Please write at least 3 words.")
    return text
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing draft

`writer/views.py`

```python
def draft_update(request, pk):
    draft = get_object_or_404(Draft, pk=pk)
    form = DraftForm(request.POST or None, instance=draft)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Draft updated.")
        return redirect("draft_detail", pk=draft.pk)
    context = {"form": form, "heading": "Edit draft"}
    return render(request, "writer/form.html", context)
```

- `instance=draft` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`writer/views.py`

```python
def draft_delete(request, pk):
    draft = get_object_or_404(Draft, pk=pk)
    if request.method == "POST":
        draft.delete()
        messages.success(request, "Draft deleted.")
        return redirect("draft_list")
    return render(request, "writer/confirm_delete.html", {"object": draft})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- The form shows an error for texts under 3 words

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second draft | Pass `instance=draft` to the form. |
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
