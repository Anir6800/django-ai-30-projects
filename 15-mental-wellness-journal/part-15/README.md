# Part 15: Save, export and delete

**Project:** Mental Wellness Journal | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save reflections with their entry, and give users full control: download everything or delete everything.

After this part you can:

- Save linked rows
- Create a file download
- Delete personal data safely

## The idea in simple words

When you leave a hostel, you can pack all your things and take them with you, and the room is cleaned. A good app gives you the same choice with your data.

- **Export:** The user can download a copy of all their data.
- **CASCADE:** When an entry is deleted, its reflections are deleted too.
- **Content-Disposition:** A header that tells the browser to save the answer as a file.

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

Open http://127.0.0.1:8000/privacy/ in your browser.

## Build it yourself, step by step

1. Create the `Reflection` model and migrate.
2. Write `services/data.py`.
3. Save the reflection and show it under the entry.
4. Add the export page.
5. Add the delete page with a password check.

## Files in this part

| File | Status |
|---|---|
| `journal/migrations/0004_reflection.py` | new |
| `journal/models.py` | changed |
| `journal/services/data.py` | new |
| `journal/templates/journal/entry_detail.html` | changed |
| `journal/templates/journal/privacy.html` | changed |
| `journal/templates/journal/reflect.html` | changed |
| `journal/urls.py` | changed |
| `journal/views.py` | changed |

## Code explained

### One function for the full job

`journal/services/data.py`

```python
def save_reflection(entry, allow_ai):
    text, source = get_reflection(entry, allow_ai)
    return Reflection.objects.create(entry=entry, text=text, source=source)
```

- Safety check, permission and answer are in `get_reflection`.
- Pages and later the API use this same function.

### Download as a file

`journal/views.py`

```python
def export(request):
    response = JsonResponse(export_data(request.user), json_dumps_params={"indent": 2})
    response["Content-Disposition"] = 'attachment; filename="my-journal.json"'
    return response
```

- `JsonResponse` turns the dictionary into JSON.
- The header gives the file its name.

### Delete everything

`journal/services/data.py`

```python
def delete_data(user):
    """Deletes entries, reflections and the PIN. The login account stays."""
    count = user.entries.count()
    user.entries.all().delete()  # reflections are deleted with their entry
    JournalLock.objects.filter(user=user).delete()
    return count
```

- Only the data of this user is deleted.
- The page asks for the account password first.

## Expected output

- A saved reflection stays under its entry
- Download gives a file `my-journal.json` with all entries
- Delete all removes every entry after the password

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: journal_reflection` | Run `makemigrations` and `migrate`. |
| The file opens in the browser | Add the `Content-Disposition` header with `attachment`. |
| Another user's entries are in the file | Start from `user.entries`, not from `Entry.objects.all()`. |

## Quick quiz

1. What does CASCADE mean?

   <details><summary>Answer</summary>When the parent row is deleted, its linked rows are deleted too.</details>

2. Why do we ask for the password before deleting?

   <details><summary>Answer</summary>So nobody else at the same computer can delete the journal.</details>

3. Why should users be able to export their data?

   <details><summary>Answer</summary>It belongs to them, and they may want to keep it or move it.</details>

---

Next: [Part 16](../part-16/README.md)
