# Part 05: Models and migrations

**Project:** Plant Disease Identifier | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for crops and their diseases using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

Think of a farm notebook. One page is for each crop, and under it you write the diseases of that crop. The page is the Crop table and the lines are the Disease table.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link between tables. One crop can have many diseases.
- **Migration:** A saved list of database changes that Django can apply.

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

1. Write both classes in `plantcare/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Crop.objects.create(name="Tomato", local_name="Tamatar")`.
5. Type `Crop.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `plantcare/migrations/0001_initial.py` | new |
| `plantcare/models.py` | changed |

## Code explained

### The Crop table

`plantcare/models.py`

```python
class Crop(models.Model):
    name = models.CharField(max_length=60, unique=True)
    local_name = models.CharField(max_length=60, blank=True, help_text="Example: Tamatar")
```

- `unique=True` stops two crops with the same name.
- `blank=True` means the local name may be empty.

### The Disease table

`plantcare/models.py`

```python
class Disease(models.Model):
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="diseases")
    name = models.CharField(max_length=100)
    main_sign = models.CharField(
        max_length=10, choices=SIGNS, help_text="What you see first on the leaf",
    )
    signs = models.TextField(help_text="How the leaf looks")
    care = models.TextField(help_text="Safe first steps")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `crop` links each disease to one crop.
- `main_sign` uses a fixed list. We compare it with the photo on Day 13.
- `care` holds safe first steps, not medicine doses.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying plantcare.0001_initial... OK`
- The shell shows `<QuerySet [<Crop: Tomato>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: plantcare_crop` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `plantcare` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A crop with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. What does a ForeignKey do?

   <details><summary>Answer</summary>It links a row to a row in another table.</details>

3. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

---

Next: [Part 06](../part-06/README.md)
