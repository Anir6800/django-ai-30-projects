# Part 09: Edit, delete and validation

**Project:** Code Explanation and Debug Tool | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and refuse code under 5 characters.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Snippet updated` shown on the next page.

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

Open http://127.0.0.1:8000/snippets/ in your browser.

## Build it yourself, step by step

1. Add `clean_code` to `SnippetForm`.
2. Write the `snippet_update` and `snippet_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `codehelper/forms.py` | changed |
| `codehelper/templates/codehelper/base.html` | changed |
| `codehelper/templates/codehelper/confirm_delete.html` | new |
| `codehelper/templates/codehelper/snippet_detail.html` | changed |
| `codehelper/urls.py` | changed |
| `codehelper/views.py` | changed |

## Code explained

### Your own rule

`codehelper/forms.py`

```python
def clean_code(self):
    code = self.cleaned_data["code"].replace("\r\n", "\n")
    if len(code) < 5:
        raise forms.ValidationError("Please write at least 5 characters of code.")
    return code
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing snippet

`codehelper/views.py`

```python
def snippet_update(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk)
    form = SnippetForm(request.POST or None, instance=snippet)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Snippet updated.")
        return redirect("snippet_detail", pk=snippet.pk)
    context = {"form": form, "heading": "Edit snippet"}
    return render(request, "codehelper/form.html", context)
```

- `instance=snippet` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`codehelper/views.py`

```python
def snippet_delete(request, pk):
    snippet = get_object_or_404(Snippet, pk=pk)
    if request.method == "POST":
        snippet.delete()
        messages.success(request, "Snippet deleted.")
        return redirect("snippet_list")
    return render(request, "codehelper/confirm_delete.html", {"object": snippet})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- The form shows an error for code under 5 characters

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second snippet | Pass `instance=snippet` to the form. |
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
