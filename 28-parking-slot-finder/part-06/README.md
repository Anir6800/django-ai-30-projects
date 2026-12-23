# Part 06: Admin panel and sample data

**Project:** Smart Parking Slot Finder | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage parking areas in the admin panel, and add 8 made-up areas with 120 slots using one command.

After this part you can:

- Create an admin user
- Register models in the admin
- Write a custom management command

## The idea in simple words

The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.

- **Admin site:** A ready website from Django for managing your tables.
- **Superuser:** A user who can do everything in the admin.
- **Management command:** Your own `python manage.py something` command.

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
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ in your browser.

## Build it yourself, step by step

1. Register both models in `parking/admin.py`.
2. Create the folders `parking/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `parking/admin.py` | changed |
| `parking/management/__init__.py` | new |
| `parking/management/commands/__init__.py` | new |
| `parking/management/commands/seed_demo.py` | new |

## Code explained

### Show slots in the admin

`parking/admin.py`

```python
@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ["name", "area", "vehicle"]
    list_filter = ["vehicle", "area"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.

### Add the sample areas

`parking/management/commands/seed_demo.py`

```python
for name, address, lat, lng, price, cars, bikes in AREAS:
    area, _ = ParkingArea.objects.get_or_create(name=name, address=address, defaults={
        "lat": lat, "lng": lng, "price_per_hour": price,
        "car_slots": cars, "bike_slots": bikes,
    })
    area.make_slots()
```

- The loop reads one line of the `AREAS` list each time.
- `get_or_create` avoids duplicate rows.
- `make_slots` adds the car and bike slots.

## Expected output

- The terminal prints `Ready: 8 parking areas with 120 slots`
- Slots can be filtered by vehicle in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| Models are missing in the admin | Register them in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. Why do we use made-up parking areas?

   <details><summary>Answer</summary>A real place could have other prices, and people may trust our wrong data.</details>

---

Next: [Part 07](../part-07/README.md)
