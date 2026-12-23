# Part 09: Edit, delete and validation

**Project:** AI Email Reply Generator | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and refuse templates without {points}.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Email template updated` shown on the next page.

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

Open http://127.0.0.1:8000/templates/ in your browser.

## Build it yourself, step by step

1. Add `PLACEHOLDERS` and `clean_body` to `TemplateForm`.
2. Write the `email_template_update` and `email_template_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/forms.py` | changed |
| `mailhelper/templates/mailhelper/base.html` | changed |
| `mailhelper/templates/mailhelper/confirm_delete.html` | new |
| `mailhelper/templates/mailhelper/email_template_detail.html` | changed |
| `mailhelper/urls.py` | changed |
| `mailhelper/views.py` | changed |

## Code explained

### Your own rule

`mailhelper/forms.py`

```python
def clean_body(self):
    body = self.cleaned_data["body"].strip()
    names = set(re.findall(r"\{(\w+)\}", body))
    if "points" not in names:
        raise forms.ValidationError("Write {points} where your own answer should go.")
    if names - PLACEHOLDERS:
        raise forms.ValidationError("Use only {name}, {topic} and {points}.")
    return body
```

- `findall` collects all words inside `{ }`.
- `names - PLACEHOLDERS` leaves only the unknown words.
- Always return the cleaned value.

### Edit an existing email template

`mailhelper/views.py`

```python
def email_template_update(request, pk):
    template = get_object_or_404(EmailTemplate, pk=pk)
    form = TemplateForm(request.POST or None, instance=template)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Email template updated.")
        return redirect("email_template_detail", pk=template.pk)
    context = {"form": form, "heading": "Edit email template"}
    return render(request, "mailhelper/form.html", context)
```

- `instance=template` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`mailhelper/views.py`

```python
def email_template_delete(request, pk):
    template = get_object_or_404(EmailTemplate, pk=pk)
    if request.method == "POST":
        template.delete()
        messages.success(request, "Email template deleted.")
        return redirect("email_template_list")
    return render(request, "mailhelper/confirm_delete.html", {"object": template})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- The form shows an error for templates without {points}

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second email template | Pass `instance=template` to the form. |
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
