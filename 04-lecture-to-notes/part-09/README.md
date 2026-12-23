# Part 09: Edit, delete and validation

**Project:** Voice Lecture-to-Notes Converter | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that a transcript is long enough to make notes.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Lecture updated` shown on the next page.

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

Open http://127.0.0.1:8000/lectures/ in your browser.

## Build it yourself, step by step

1. Add `clean_transcript` to `LectureForm`.
2. Write the `lecture_update` and `lecture_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `lectures/forms.py` | changed |
| `lectures/templates/lectures/base.html` | changed |
| `lectures/templates/lectures/confirm_delete.html` | new |
| `lectures/templates/lectures/lecture_detail.html` | changed |
| `lectures/urls.py` | changed |
| `lectures/views.py` | changed |

## Code explained

### Your own rule

`lectures/forms.py`

```python
def clean_transcript(self):
    text = self.cleaned_data["transcript"].strip()
    if len(text.split()) < 50:
        raise forms.ValidationError("Please write at least 50 words.")
    return text
```

- The name must be `clean_` plus the field name.
- `split()` cuts the text into words, so we can count them.
- Always return the cleaned value.

### Edit an existing lecture

`lectures/views.py`

```python
def lecture_update(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk)
    form = LectureForm(request.POST or None, instance=lecture)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Lecture updated.")
        return redirect("lecture_detail", pk=lecture.pk)
    context = {"form": form, "heading": "Edit lecture"}
    return render(request, "lectures/form.html", context)
```

- `instance=lecture` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`lectures/views.py`

```python
def lecture_delete(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk)
    if request.method == "POST":
        lecture.delete()
        messages.success(request, "Lecture deleted.")
        return redirect("lecture_list")
    return render(request, "lectures/confirm_delete.html", {"object": lecture})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A short transcript shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second lecture | Pass `instance=lecture` to the form. |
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
