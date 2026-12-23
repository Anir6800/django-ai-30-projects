# Part 05: Models and migrations

**Project:** Smart Parking Slot Finder | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for parking areas and their slots using Python classes.

After this part you can:

- Write Django models
- Connect two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved parking area is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. One area has many slots.
- **Unique constraint:** A rule in the database: one area cannot have two slots named C1.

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
python manage.py shell
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Write the three classes in `parking/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `area = ParkingArea.objects.create(name="City Mall Parking", address="Navrangpura", lat=23.0365, lng=72.5611, price_per_hour=30, car_slots=6, bike_slots=6)`.
5. Type `area.make_slots()` and then `area.slots.all()`.

## Files in this part

| File | Status |
|---|---|
| `parking/migrations/0001_initial.py` | new |
| `parking/models.py` | changed |

## Code explained

### The ParkingArea table

`parking/models.py`

```python
class ParkingArea(models.Model):
    name = models.CharField(max_length=80)
    address = models.CharField(max_length=120, help_text="Street or part of the city")
    lat = models.FloatField("latitude")
    lng = models.FloatField("longitude")
    price_per_hour = models.PositiveIntegerField("price per hour (Rs)")
    car_slots = models.PositiveSmallIntegerField("number of car slots", default=5)
    bike_slots = models.PositiveSmallIntegerField("number of bike slots", default=5)
```

- Each field becomes one column.
- Latitude and longitude are the position on the map.

### Make the slots

`parking/models.py`

```python
def make_slots(self):
    """Adds the missing slots: C1, C2 ... for cars and B1, B2 ... for bikes."""
    plan = [(Vehicle.CAR, "C", self.car_slots), (Vehicle.BIKE, "B", self.bike_slots)]
    for vehicle, letter, total in plan:
        for number in range(1, total + 1):
            name = f"{letter}{number}"
            self.slots.get_or_create(name=name, defaults={"vehicle": vehicle})
```

- Car slots start with C and bike slots with B.
- `get_or_create` adds only the slots that are missing.

### The Slot table

`parking/models.py`

```python
class Slot(models.Model):
    """One marked place on the ground for one vehicle."""
    area = models.ForeignKey(ParkingArea, on_delete=models.CASCADE, related_name="slots")
    name = models.CharField(max_length=5)
    vehicle = models.CharField(max_length=4, choices=Vehicle.choices)
```

- Each slot belongs to one area.
- `CASCADE` removes the slots when the area is deleted.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying parking.0001_initial... OK`
- `area.slots.count()` returns 12
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: parking_parkingarea` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `parking` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | This area already has a slot with that name. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why is Slot a separate table?

   <details><summary>Answer</summary>One area has many slots, and each slot needs its own bookings.</details>

---

Next: [Part 06](../part-06/README.md)
