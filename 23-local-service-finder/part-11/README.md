# Part 11: Only the owner can change a service

**Project:** Local Service Finder | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every provider to its owner. Everyone can read it, but only the owner can change it.

After this part you can:

- Add a ForeignKey
- Save the logged-in user as the owner
- Stop users from editing other people's data

## The idea in simple words

Think of shop boards in a market. Everybody can read every board, but only the shop owner can repaint it.

- **ForeignKey:** A link from one table to another. One user can offer many services.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Public and private:** Service and price are public. The phone number is private.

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

Open http://127.0.0.1:8000/providers/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `Provider`.
2. Run `makemigrations` and `migrate`.
3. Set the owner in `provider_create`.
4. Use `owner=request.user` in edit and delete.
5. Show a My service, Member or Sample badge.
6. Show the phone only to the owner.

## Files in this part

| File | Status |
|---|---|
| `services_app/admin.py` | changed |
| `services_app/management/commands/seed_demo.py` | changed |
| `services_app/migrations/0002_provider_owner.py` | new |
| `services_app/models.py` | changed |
| `services_app/templates/services_app/provider_detail.html` | changed |
| `services_app/templates/services_app/provider_list.html` | changed |
| `services_app/views.py` | changed |

## Code explained

### The owner field

`services_app/models.py`

```python
class Provider(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="providers",
        help_text="Empty means a made-up sample provider",
    )
```

- `null=True` allows sample providers without an owner.
- `CASCADE` removes the services when the account is deleted.

### Save the owner

`services_app/views.py`

```python
def provider_create(request):
    form = ProviderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        provider = form.save(commit=False)
        provider.owner = request.user
        provider.save()
        messages.success(request, "Provider added.")
        return redirect("provider_detail", pk=provider.pk)
    context = {"form": form, "heading": "Offer a service"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`services_app/views.py`

```python
def provider_update(request, pk):
    provider = get_object_or_404(Provider, pk=pk, owner=request.user)
    form = ProviderForm(request.POST or None, instance=provider)
```

- The search includes `owner=request.user`.
- Other users get a 404 page.

## Expected output

- Sample providers have a grey badge
- Your own service has a green badge and Edit/Delete buttons
- Another user can read your service but cannot edit it

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample providers have no owner. |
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
