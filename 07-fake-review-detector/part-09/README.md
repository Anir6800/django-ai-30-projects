# Part 09: Edit, delete and validation

**Project:** Fake Product Review Detector | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and refuse reviews under 10 characters.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Review updated` shown on the next page.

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

Open http://127.0.0.1:8000/reviews/ in your browser.

## Build it yourself, step by step

1. Add `clean_text` to `ReviewForm`.
2. Write the `review_update` and `review_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `reviews/forms.py` | changed |
| `reviews/templates/reviews/base.html` | changed |
| `reviews/templates/reviews/confirm_delete.html` | new |
| `reviews/templates/reviews/review_detail.html` | changed |
| `reviews/urls.py` | changed |
| `reviews/views.py` | changed |

## Code explained

### Your own rule

`reviews/forms.py`

```python
def clean_text(self):
    text = self.cleaned_data["text"].strip()
    if len(text) < 10:
        raise forms.ValidationError("Please write at least 10 characters.")
    return text
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing review

`reviews/views.py`

```python
def review_update(request, pk):
    review = get_object_or_404(Review, pk=pk)
    form = ReviewForm(request.POST or None, instance=review)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Review updated.")
        return redirect("review_detail", pk=review.pk)
    return render(request, "reviews/form.html", {"form": form, "heading": "Edit review"})
```

- `instance=review` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`reviews/views.py`

```python
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == "POST":
        review.delete()
        messages.success(request, "Review deleted.")
        return redirect("review_list")
    return render(request, "reviews/confirm_delete.html", {"object": review})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- The form shows an error for reviews under 10 characters

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second review | Pass `instance=review` to the form. |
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
