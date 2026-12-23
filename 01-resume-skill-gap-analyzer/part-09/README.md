# Part 09: Edit, delete and validation

**Project:** AI Resume Skill-Gap Analyzer | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that descriptions are long enough to be useful.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Job updated` shown on the next page.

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

Open http://127.0.0.1:8000/jobs/ in your browser.

## Build it yourself, step by step

1. Add `clean_description` to `JobForm`.
2. Write the `job_update` and `job_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `analyzer/forms.py` | changed |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/templates/analyzer/confirm_delete.html` | new |
| `analyzer/templates/analyzer/job_detail.html` | changed |
| `analyzer/urls.py` | changed |
| `analyzer/views.py` | changed |

## Code explained

### Your own rule

`analyzer/forms.py`

```python
def clean_description(self):
    text = self.cleaned_data["description"].strip()
    if len(text) < 50:
        raise forms.ValidationError("Please write at least 50 characters.")
    return text
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing job

`analyzer/views.py`

```python
def job_update(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job updated.")
        return redirect("job_detail", pk=job.pk)
    return render(request, "analyzer/form.html", {"form": form, "heading": "Edit job"})
```

- `instance=job` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`analyzer/views.py`

```python
def job_delete(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)
    if request.method == "POST":
        job.delete()
        messages.success(request, "Job deleted.")
        return redirect("job_list")
    return render(request, "analyzer/confirm_delete.html", {"object": job})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A short description shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second job | Pass `instance=job` to the form. |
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
