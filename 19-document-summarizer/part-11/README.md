# Part 11: Private data for each user

**Project:** Smart Document Summarizer | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every document to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey to the user
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **Owner:** A link from each row to one user. One user can have many documents.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Custom QuerySet:** Your own reusable filter, such as `visible_to(user)`.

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

Open http://127.0.0.1:8000/documents/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Document`.
2. Add `DocumentQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `document_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a My document or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `docs/admin.py` | changed |
| `docs/management/commands/seed_demo.py` | changed |
| `docs/migrations/0002_document_owner.py` | new |
| `docs/models.py` | changed |
| `docs/templates/docs/document_detail.html` | changed |
| `docs/templates/docs/document_list.html` | changed |
| `docs/views.py` | changed |

## Code explained

### One rule, used everywhere

`docs/models.py`

```python
class DocumentQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample documents (no owner) plus the user's own documents."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample documents.
- Every page uses this same rule.

### Save the owner

`docs/views.py`

```python
def document_create(request):
    form = DocumentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.owner = request.user
        document.save()
        messages.success(request, "Document added.")
        return redirect("document_detail", pk=document.pk)
    context = {"form": form, "heading": "Add a document"}
    return render(request, "docs/form.html", context)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`docs/views.py`

```python
def document_update(request, pk):
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    form = DocumentForm(request.POST or None, instance=document)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the document exists.

## Expected output

- Sample documents have a grey badge
- Your own document has a green badge and Edit/Delete buttons
- Another user cannot open your document

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample documents have no owner. |
| Only the buttons are hidden | Hiding is not security. Check the owner in the view too. |
| `no such column: owner_id` | Run `makemigrations` and `migrate`. |

## Quick quiz

1. Authentication or authorization: which one checks permission?

   <details><summary>Answer</summary>Authorization.</details>

2. Why use commit=False?

   <details><summary>Answer</summary>To add the owner before saving.</details>

3. Is hiding the Edit button enough?

   <details><summary>Answer</summary>No. The view must also check the owner.</details>

---

Next: [Part 12](../part-12/README.md)
