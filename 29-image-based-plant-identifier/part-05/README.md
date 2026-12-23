# Part 05: Models and migrations

**Project:** Image-Based Plant Identifier | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for plants and plant types using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

Think of an identity card for each plant. Every card has the same boxes: name, leaf shape, edge, size and smell. The model is the empty card, and each row is a filled card.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link between tables. One plant type, such as Tree, can have many plants.
- **Choices:** A fixed list of allowed values, so everyone uses the same words.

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

1. Write both classes in `plantid/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `PlantType.objects.create(name="Herb")`.
5. Type `PlantType.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `plantid/migrations/0001_initial.py` | new |
| `plantid/models.py` | changed |

## Code explained

### Fixed lists of values

`plantid/models.py`

```python
SHAPES = [
    ("oval", "Oval, like an egg"), ("heart", "Heart"), ("long", "Long and narrow"),
    ("feather", "Many small leaves on one stem"), ("hand", "Like an open hand"),
]
EDGES = [("smooth", "Smooth"), ("toothed", "Small teeth"), ("spiny", "Sharp spines")]
SIZES = [("small", "Up to 6 cm"), ("medium", "6 to 15 cm"), ("large", "More than 15 cm")]
SMELLS = [("yes", "Pleasant smell"), ("no", "No special smell")]
COLOURS = [("dark", "Dark green"), ("light", "Light green"), ("other", "Another colour")]
```

- The first word is saved, the second text is shown.
- On Day 13 we compare these words with the user's answers.

### The card of one plant

`plantid/models.py`

```python
plant_type = models.ForeignKey(PlantType, on_delete=models.PROTECT, related_name="plants")
leaf_shape = models.CharField(max_length=10, choices=SHAPES)
leaf_edge = models.CharField(max_length=10, choices=EDGES)
leaf_size = models.CharField(max_length=10, choices=SIZES, help_text="Length of one leaf")
leaf_smell = models.CharField(max_length=5, choices=SMELLS, help_text="When you rub it")
leaf_colour = models.CharField(max_length=10, choices=COLOURS)
```

- `plant_type` links each plant to one type.
- `PROTECT` stops you from deleting a type that is still in use.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying plantid.0001_initial... OK`
- The shell shows `<QuerySet [<PlantType: Herb>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: plantid_planttype` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `plantid` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A plant type with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Why do we use choices for the leaf shape?

   <details><summary>Answer</summary>So the same shape always has the same word, and Python can compare it.</details>

3. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

---

Next: [Part 06](../part-06/README.md)
