# Part 15: Save attempts and show history

**Project:** AI Language Pronunciation Assistant | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every attempt, so students can open old results and see their progress.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Read related tables quickly

## The idea in simple words

A sports coach writes down every practice time. One number says little, but the full list shows if the player is getting better.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **select_related:** Reads linked rows in one database query.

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

Open http://127.0.0.1:8000/history/ in your browser.

## Build it yourself, step by step

1. Create the `Attempt` model and migrate.
2. Write `services/practice.py`.
3. Make the practice view save and redirect.
4. Add list, detail and delete pages.
5. Add a Try again button.
6. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `speaking/admin.py` | changed |
| `speaking/migrations/0003_attempt.py` | new |
| `speaking/models.py` | changed |
| `speaking/services/practice.py` | new |
| `speaking/templates/speaking/attempt_detail.html` | new |
| `speaking/templates/speaking/attempt_list.html` | new |
| `speaking/templates/speaking/base.html` | changed |
| `speaking/templates/speaking/practice.html` | changed |
| `speaking/urls.py` | changed |
| `speaking/views.py` | changed |

## Code explained

### One function for the full job

`speaking/services/practice.py`

```python
def save_attempt(user, phrase, said, by_voice=False):
    result = compare(phrase.text, said)
    tip, source = get_tip(phrase, result)
    return Attempt.objects.create(
        owner=user, phrase=phrase, said=said, by_voice=by_voice,
        tip=tip, tip_source=source, **result,
    )
```

- Compare, get a tip, save.
- `**result` fills score, words and missed.

### A very short view

`speaking/views.py`

```python
def phrase_practice(request, pk):
    phrase = get_object_or_404(Phrase.objects.visible_to(request.user), pk=pk)
    form = PracticeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        attempt = save_attempt(request.user, phrase, **form.cleaned_data)
        return redirect("attempt_detail", pk=attempt.pk)
    return render(request, "speaking/practice.html", {"phrase": phrase, "form": form})
```

- All the work is in the service.
- Redirect to the saved result.

### Fast history

`speaking/views.py`

```python
def attempt_list(request):
    attempts = request.user.attempts.select_related("phrase__language")
    return render(request, "speaking/attempt_list.html", {"attempts": attempts})
```

- Only the user's own attempts are read.
- `phrase__language` reads the phrase and its language together.

## Expected output

- After Check you go to a saved result page
- History lists every attempt with its score
- Results are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: speaking_attempt` | Run `makemigrations` and `migrate`. |
| Attempts of all users are visible | Use `request.user.attempts`, not `Attempt.objects.all()`. |
| Deleting a phrase also removes its attempts | This is what `CASCADE` does. It is expected here. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. What does CASCADE mean?

   <details><summary>Answer</summary>When the parent row is deleted, its linked rows are deleted too.</details>

3. Why use select_related?

   <details><summary>Answer</summary>To avoid a separate query for each row.</details>

---

Next: [Part 16](../part-16/README.md)
