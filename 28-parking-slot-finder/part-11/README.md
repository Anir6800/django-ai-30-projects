# Part 11: Only the owner can change a parking area

**Project:** Smart Parking Slot Finder | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every parking area to its owner. Everyone can see it, but only the owner can change it.

After this part you can:

- Add a ForeignKey
- Save the logged-in user as the owner
- Stop users from editing other people's data

## The idea in simple words

Think of shop boards in a market. Everybody can read every board, but only the shop owner can repaint it.

- **ForeignKey:** A link from one table to another. One user can own many parking areas.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Sample data:** Areas without an owner are samples. Nobody can edit them on the website.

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

Open http://127.0.0.1:8000/areas/ in your browser.

## Build it yourself, step by step

1. Add the `owner` field to `ParkingArea`.
2. Run `makemigrations` and `migrate`.
3. Set the owner in `area_create`.
4. Use `owner=request.user` in edit and delete.
5. Show a My parking, Member or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `parking/admin.py` | changed |
| `parking/management/commands/seed_demo.py` | changed |
| `parking/migrations/0002_area_owner.py` | new |
| `parking/models.py` | changed |
| `parking/templates/parking/area_detail.html` | changed |
| `parking/templates/parking/area_list.html` | changed |
| `parking/views.py` | changed |

## Code explained

### The owner field

`parking/models.py`

```python
class ParkingArea(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="parking_areas",
        help_text="Empty means a made-up sample area",
    )
```

- `null=True` allows sample areas without an owner.
- `CASCADE` removes the areas when the account is deleted.

### Save the owner

`parking/views.py`

```python
def area_create(request):
    form = AreaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        area = form.save(commit=False)
        area.owner = request.user
        area.save()
        area.make_slots()
        messages.success(request, "Parking area added.")
        return redirect("area_detail", pk=area.pk)
    context = {"form": form, "heading": "Add a parking area"}
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`parking/views.py`

```python
def area_update(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk, owner=request.user)
    form = AreaForm(request.POST or None, instance=area)
```

- The search includes `owner=request.user`.
- Other users get a 404 page.

## Expected output

- Sample areas have a grey badge
- Your own area has a green badge and Edit/Delete buttons
- Another user can see your area but cannot edit it

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample areas have no owner. |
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
