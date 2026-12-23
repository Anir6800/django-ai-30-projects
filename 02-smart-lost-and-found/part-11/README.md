# Part 11: Owners and hidden contact details

**Project:** Smart Lost-and-Found Matcher | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every item to its owner. Everyone can see the item, but only the owner can change it or see the contact.

After this part you can:

- Link items to users
- Stop users from editing other people's items
- Hide private details from other users

## The idea in simple words

Think of a notice board in a college. Everyone can read your notice, but only you may change it. Your phone number stays with the office until the right person comes.

- **Owner:** The user who created the row. We save it with a ForeignKey.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Private field:** Data that is saved but not shown to everyone, such as a phone number.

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

Open http://127.0.0.1:8000/items/ in your browser.

## Build it yourself, step by step

1. Add `owner` and `contact` to the `Item` model.
2. Write `contact_visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `item_create`.
5. Use `owner=request.user` in edit and delete.
6. Show My item and Sample badges.

## Files in this part

| File | Status |
|---|---|
| `lostfound/admin.py` | changed |
| `lostfound/forms.py` | changed |
| `lostfound/management/commands/seed_demo.py` | changed |
| `lostfound/migrations/0002_item_owner_contact.py` | new |
| `lostfound/models.py` | changed |
| `lostfound/templates/lostfound/item_detail.html` | changed |
| `lostfound/templates/lostfound/item_list.html` | changed |
| `lostfound/views.py` | changed |

## Code explained

### Save the owner

`lostfound/views.py`

```python
def item_create(request):
    form = ItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        messages.success(request, "Item added.")
        return redirect("item_detail", pk=item.pk)
    context = {"form": form, "heading": "Report an item"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`lostfound/views.py`

```python
def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    form = ItemForm(request.POST or None, instance=item)
```

- The search includes `owner=request.user`.
- Other users get a 404 page.

### One rule for the contact

`lostfound/models.py`

```python
def contact_visible_to(self, user):
    return self.owner_id is not None and self.owner_id == user.id
```

- The rule is in the model, so every page uses the same one.
- Sample items have no owner, so nobody sees a contact.

## Expected output

- Your own item has a My item badge and Edit/Delete buttons
- Another user sees the item, but the contact says Hidden
- Another user cannot open your edit page

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample items have no owner. |
| Only the buttons are hidden | Hiding is not security. Check the owner in the view too. |
| The contact is in the page source | Do not send it to the template and hide it with CSS. Do not print it at all. |

## Quick quiz

1. Authentication or authorization: which one checks permission?

   <details><summary>Answer</summary>Authorization.</details>

2. Why use commit=False?

   <details><summary>Answer</summary>To add the owner before saving.</details>

3. Is hiding the Edit button enough?

   <details><summary>Answer</summary>No. The view must also check the owner.</details>

---

Next: [Part 12](../part-12/README.md)
