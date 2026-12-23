# Part 09: Edit, delete and validation

**Project:** AI Language Pronunciation Assistant | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that every phrase has at least two words.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Phrase updated` shown on the next page.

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

Open http://127.0.0.1:8000/phrases/ in your browser.

## Build it yourself, step by step

1. Add `clean_text` to `PhraseForm`.
2. Write the `phrase_update` and `phrase_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `speaking/forms.py` | changed |
| `speaking/templates/speaking/base.html` | changed |
| `speaking/templates/speaking/confirm_delete.html` | new |
| `speaking/templates/speaking/phrase_detail.html` | changed |
| `speaking/urls.py` | changed |
| `speaking/views.py` | changed |

## Code explained

### Your own rule

`speaking/forms.py`

```python
def clean_text(self):
    text = self.cleaned_data["text"].strip()
    if len(text.split()) < 2:
        raise forms.ValidationError("Please write at least 2 words.")
    return text
```

- The name must be `clean_` plus the field name.
- `split()` cuts the text into words, so we can count them.
- Always return the cleaned value.

### Edit an existing phrase

`speaking/views.py`

```python
def phrase_update(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk)
    form = PhraseForm(request.POST or None, instance=phrase)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Phrase updated.")
        return redirect("phrase_detail", pk=phrase.pk)
    context = {"form": form, "heading": "Edit phrase"}
    return render(request, "speaking/form.html", context)
```

- `instance=phrase` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`speaking/views.py`

```python
def phrase_delete(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk)
    if request.method == "POST":
        phrase.delete()
        messages.success(request, "Phrase deleted.")
        return redirect("phrase_list")
    return render(request, "speaking/confirm_delete.html", {"object": phrase})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A phrase with one word shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second phrase | Pass `instance=phrase` to the form. |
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
