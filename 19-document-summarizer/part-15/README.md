# Part 15: Save summaries and history

**Project:** Smart Document Summarizer | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every summary with its numbers, so the user can open it again later.

After this part you can:

- Save lists with JSONField
- Put one full job in a service function
- Show and delete old results

## The idea in simple words

A photo shop keeps a copy of your order with a number and a date. You can ask for it again next month without taking the photo again.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Property:** A value that is calculated when you ask for it and is not saved.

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

Open http://127.0.0.1:8000/summaries/ in your browser.

## Build it yourself, step by step

1. Create the `Summary` model and migrate.
2. Write `services/history.py`.
3. Change `document_summary` to save and redirect.
4. Add list, detail and delete pages. Remove `document_summary.html`.
5. Add My summaries to the menu.

## Files in this part

| File | Status |
|---|---|
| `docs/admin.py` | changed |
| `docs/migrations/0004_summary.py` | new |
| `docs/models.py` | changed |
| `docs/services/history.py` | new |
| `docs/templates/docs/base.html` | changed |
| `docs/templates/docs/summary_detail.html` | new |
| `docs/templates/docs/summary_list.html` | new |
| `docs/urls.py` | changed |
| `docs/views.py` | changed |

## Code explained

### Make and save

`docs/services/history.py`

```python
def create_summary(user, document, length, use_ai):
    result, source = get_summary(document.text, length, use_ai)
    return Summary.objects.create(
        owner=user, document=document, length=length, source=source,
        words_before=len(document.text.split()),
        words_after=count_words(result["points"]),
        **result,
    )
```

- The summary comes from Gemini or from our own code.
- `**result` fills points, keywords and questions.

### A short view

`docs/views.py`

```python
def document_summary(request, pk):
    document = get_object_or_404(Document.objects.visible_to(request.user), pk=pk)
    length = request.POST.get("length")
    if length not in LENGTHS:
        length = "medium"
    use_ai = "use_ai" in request.POST  # a checkbox is sent only when it is ticked
    summary = create_summary(request.user, document, length, use_ai)
```

- The service does the work.
- A redirect stops a second summary when the page is refreshed.

### Calculate when needed

`docs/models.py`

```python
@property
def shorter(self):
    return percent_shorter(self.words_before, self.words_after)
```

- `shorter` is used like a field in templates.
- It is always correct, because it is calculated from saved numbers.

## Expected output

- Summarize opens a saved page with its own address
- My summaries shows the words before and after
- Another user cannot open your summary

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: docs_summary` | Run `makemigrations` and `migrate`. |
| `TypeError: unexpected keyword arguments` | The names in the result and in the model must be the same. |
| Refresh makes a new summary | Redirect after saving. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we put the job in a service function?

   <details><summary>Answer</summary>The page and the API can use the same code.</details>

3. Is a property saved in the database?

   <details><summary>Answer</summary>No. It is calculated each time.</details>

---

Next: [Part 16](../part-16/README.md)
