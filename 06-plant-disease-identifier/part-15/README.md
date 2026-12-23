# Part 15: Save results and show history

**Project:** Plant Disease Identifier | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every check so users can compare how a plant changes over time.

After this part you can:

- Save a dictionary with JSONField
- Link many rows with ManyToManyField
- Move shared logic to a service

## The idea in simple words

A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it. We keep such a file for each plant.

- **JSONField:** One column that can keep a Python list or dictionary, such as the colour shares.
- **ManyToManyField:** Links many rows on both sides. One result can have many diseases, and one disease many results.
- **Service function:** One function that does the full job, used by pages and later by the API.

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

Open http://127.0.0.1:8000/leaves/ in your browser.

## Build it yourself, step by step

1. Create the `Checkup` model and migrate.
2. Write `services/checkup.py`.
3. Make the `leaf_check` view save and redirect.
4. Add list, detail and delete pages.
5. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `plantcare/admin.py` | changed |
| `plantcare/migrations/0004_checkup.py` | new |
| `plantcare/models.py` | changed |
| `plantcare/services/checkup.py` | new |
| `plantcare/templates/plantcare/base.html` | changed |
| `plantcare/templates/plantcare/checkup_list.html` | new |
| `plantcare/templates/plantcare/result.html` | changed |
| `plantcare/urls.py` | changed |
| `plantcare/views.py` | changed |

## Code explained

### One function for the full job

`plantcare/services/checkup.py`

```python
def run_checkup(leaf):
    with leaf.photo.open("rb") as file:
        result = check_leaf(open_photo(file))
    diseases = Disease.objects.visible_to(leaf.owner).filter(
        crop=leaf.crop, main_sign=result["sign"]
    )
    advice, source = get_advice(leaf, result, diseases)
    checkup = Checkup.objects.create(
        leaf=leaf, advice=advice, advice_source=source, **result
    )
    checkup.diseases.set(diseases)
    return checkup
```

- Check the colours, get advice, save.
- `**result` fills sign, confidence and shares.
- The linked diseases are added on the next line.

### A very short view

`plantcare/views.py`

```python
def leaf_check(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    checkup = run_checkup(leaf)
    return redirect("checkup_detail", pk=checkup.pk)
```

- All the work is in the service.
- Redirect to the saved result.

### Only the owner's results

`plantcare/views.py`

```python
def checkup_detail(request, pk):
    checkup = get_object_or_404(Checkup, pk=pk, leaf__owner=request.user)
    diseases = checkup.diseases.all()
    context = {"result": checkup, "leaf": checkup.leaf, "diseases": diseases}
    return render(request, "plantcare/result.html", context)
```

- `leaf__owner` follows the link from the result to the leaf and its owner.
- Other users get a 404.

## Expected output

- After Check this leaf you go to a saved result page
- History lists every result with its share of green
- Results are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: plantcare_checkup` | Run `makemigrations` and `migrate`. |
| `needs to have a value for field id` for diseases | Save the result first, then use `diseases.set(...)`. |
| Results of all users are visible | Filter with `leaf__owner=request.user`. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. When do we need a ManyToManyField?

   <details><summary>Answer</summary>When rows on both sides can have many links.</details>

3. What happens to the results when a leaf photo is deleted?

   <details><summary>Answer</summary>They are deleted too, because of CASCADE.</details>

---

Next: [Part 16](../part-16/README.md)
