# Part 11: Private data for each user

**Project:** AI Email Reply Generator | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every email template to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many email templates.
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

Open http://127.0.0.1:8000/templates/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `EmailTemplate`.
2. Add `TemplateQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `email_template_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a Mine or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/admin.py` | changed |
| `mailhelper/management/commands/seed_demo.py` | changed |
| `mailhelper/migrations/0002_email_template_owner.py` | new |
| `mailhelper/models.py` | changed |
| `mailhelper/templates/mailhelper/email_template_detail.html` | changed |
| `mailhelper/templates/mailhelper/email_template_list.html` | changed |
| `mailhelper/views.py` | changed |

## Code explained

### One rule, used everywhere

`mailhelper/models.py`

```python
class TemplateQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample email templates (no owner) plus the user's own email templates."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)
```

- `Q(...) | Q(...)` means OR.
- Guests see only sample email templates.
- Every page uses this same rule.

### Save the owner

`mailhelper/views.py`

```python
def email_template_create(request):
    form = TemplateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        template = form.save(commit=False)
        template.owner = request.user
        template.save()
        messages.success(request, "Email template added.")
        return redirect("email_template_detail", pk=template.pk)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`mailhelper/views.py`

```python
def email_template_update(request, pk):
    template = get_object_or_404(EmailTemplate, pk=pk, owner=request.user)
    form = TemplateForm(request.POST or None, instance=template)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the email template exists.

## Expected output

- Sample email templates have a grey badge
- Your own email template has a green badge and Edit/Delete buttons
- Another user cannot open your email template

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample email templates have no owner. |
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
