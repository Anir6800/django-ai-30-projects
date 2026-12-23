# Part 09: Edit, delete and validation

**Project:** AI Mock Interview Room | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and make sure every question has at least two key points.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Question updated` shown on the next page.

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

Open http://127.0.0.1:8000/questions/ in your browser.

## Build it yourself, step by step

1. Add `clean_key_points` to `QuestionForm`.
2. Write the `question_update` and `question_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `interview/forms.py` | changed |
| `interview/templates/interview/base.html` | changed |
| `interview/templates/interview/confirm_delete.html` | new |
| `interview/templates/interview/question_detail.html` | changed |
| `interview/urls.py` | changed |
| `interview/views.py` | changed |

## Code explained

### Your own rule

`interview/forms.py`

```python
def clean_key_points(self):
    points = [p.strip() for p in self.cleaned_data["key_points"].split(",") if p.strip()]
    if len(points) < 2:
        raise forms.ValidationError("Please write at least 2 key points with commas.")
    return ", ".join(points)
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing question

`interview/views.py`

```python
def question_update(request, pk):
    question = get_object_or_404(Question, pk=pk)
    form = QuestionForm(request.POST or None, instance=question)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Question updated.")
        return redirect("question_detail", pk=question.pk)
    context = {"form": form, "heading": "Edit question"}
    return render(request, "interview/form.html", context)
```

- `instance=question` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`interview/views.py`

```python
def question_delete(request, pk):
    question = get_object_or_404(Question, pk=pk)
    if request.method == "POST":
        question.delete()
        messages.success(request, "Question deleted.")
        return redirect("question_list")
    return render(request, "interview/confirm_delete.html", {"object": question})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- Only one key point shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second question | Pass `instance=question` to the form. |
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
