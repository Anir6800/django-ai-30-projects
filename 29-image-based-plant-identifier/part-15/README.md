# Part 15: Save results and choose your plant

**Project:** Image-Based Plant Identifier | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every search with its three plants, show a history and let the user confirm the right plant.

After this part you can:

- Save one result with many matches
- Move shared logic to a service
- Let the user make the final choice

## The idea in simple words

Three friends suggest a name for your plant. You write all three names in your notebook, look at the real plant and then put a tick next to the right one.

- **One to many:** One result has three matches. Each match is a row that points to its result.
- **SET_NULL:** If a plant is deleted, the result stays and only the choice becomes empty.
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

1. Create the `Identification` and `Match` models and migrate.
2. Write `run_identification` in `services/search.py`.
3. Make the `leaf_identify` view save and redirect.
4. Add list, detail, choose and delete views.
5. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `plantid/admin.py` | changed |
| `plantid/migrations/0004_results.py` | new |
| `plantid/models.py` | changed |
| `plantid/services/search.py` | new |
| `plantid/templates/plantid/base.html` | changed |
| `plantid/templates/plantid/result.html` | changed |
| `plantid/templates/plantid/result_list.html` | new |
| `plantid/urls.py` | changed |
| `plantid/views.py` | changed |

## Code explained

### Save one result and its matches

`plantid/services/search.py`

```python
result = Identification.objects.create(
    leaf=leaf, leaf_colour=colour, confidence=get_confidence(matches),
    opinion=opinion, opinion_source=source,
)
for match in matches:
    Match.objects.create(result=result, **match)
return result
```

- First the result, then its matches.
- `**match` fills plant, score and reasons.

### A very short view

`plantid/views.py`

```python
def leaf_identify(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    result = run_identification(leaf)
    return redirect("result_detail", pk=result.pk)
```

- All the work is in the service.
- Redirect to the saved result.

### The user makes the final choice

`plantid/views.py`

```python
def result_choose(request, pk, match_pk):
    result = get_object_or_404(Identification, pk=pk, leaf__owner=request.user)
    match = get_object_or_404(result.matches, pk=match_pk)
    result.chosen_plant = match.plant
    result.save(update_fields=["chosen_plant"])
    messages.success(request, f"Saved: this is {match.plant}.")
    return redirect("result_detail", pk=result.pk)
```

- `result.matches` allows only one of these three plants.
- `leaf__owner` stops other users.

## Expected output

- Find the plant opens a saved result page
- This is my plant shows a Your choice badge
- History shows the closest plant and your choice

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `got an unexpected keyword argument` | The keys of `match` must be the same as the field names of `Match`. |
| `no such table: plantid_match` | Run `makemigrations` and `migrate`. |
| Results of all users are visible | Filter with `leaf__owner=request.user`. |

## Quick quiz

1. Why do we save the matches in their own table?

   <details><summary>Answer</summary>One result has many matches, and each one links to a plant.</details>

2. What does SET_NULL do?

   <details><summary>Answer</summary>It empties the link when the linked row is deleted.</details>

3. Why does the user choose the final plant?

   <details><summary>Answer</summary>The user can see the whole plant, and the app sees only a few facts.</details>

---

Next: [Part 16](../part-16/README.md)
