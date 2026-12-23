# Part 15: Save plans and show history

**Project:** AI Travel Day Planner | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every plan, so students can open old plans and compare them.

After this part you can:

- Save a full plan with JSONField
- Move shared logic to a service
- Check the owner through a linked table

## The idea in simple words

A travel agent gives you a printed plan and keeps a copy in your file. Next time you can say: the same as last year, please.

- **JSONField:** Here it keeps the full list of stops, exactly as it was planned.
- **Service function:** One function that does the full work, used by pages and later by the API.
- **select_related:** Reads linked rows in one database query.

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

Open http://127.0.0.1:8000/plans/ in your browser.

## Build it yourself, step by step

1. Create the `Plan` model and migrate.
2. Write `services/planning.py`.
3. Make `trip_detail` save the plan and redirect.
4. Add list, detail and delete pages.
5. Add My plans to the menu.

## Files in this part

| File | Status |
|---|---|
| `travel/admin.py` | changed |
| `travel/migrations/0004_plan.py` | new |
| `travel/models.py` | changed |
| `travel/services/planning.py` | new |
| `travel/templates/travel/base.html` | changed |
| `travel/templates/travel/plan_detail.html` | new |
| `travel/templates/travel/plan_list.html` | new |
| `travel/templates/travel/trip_detail.html` | changed |
| `travel/urls.py` | changed |
| `travel/views.py` | changed |

## Code explained

### One function for everything

`travel/services/planning.py`

```python
def save_plan(trip):
    result = plan_trip(trip)
    tips, source = get_tips(trip.city, result["stops"])
    return Plan.objects.create(trip=trip, tips=tips, tips_source=source, **result)
```

- Plan, get tips, save.
- `**result` fills stops, skipped, cost and distance.

### A very short view

`travel/views.py`

```python
def trip_detail(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    if request.method == "POST":
        plan = save_plan(trip)
        return redirect("plan_detail", pk=plan.pk)
    context = {"trip": trip, "places": trip.places()}
    return render(request, "travel/trip_detail.html", context)
```

- GET shows the trip. POST makes a plan.
- Then we open the saved plan.

### Check the owner

`travel/views.py`

```python
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, pk=pk, trip__owner=request.user)
    return render(request, "travel/plan_detail.html", {
        "result": plan, "trip": plan.trip, "map_data": route_map(plan.trip, plan.stops),
    })
```

- `trip__owner` means: go to the trip, then to its owner.
- Other users get a 404 page.

## Expected output

- After Make my plan you go to a saved plan page
- My plans lists cost, distance and number of stops
- Plans are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: travel_plan` | Run `makemigrations` and `migrate`. |
| Plans of all users are visible | Filter with `trip__owner=request.user`. |
| An old plan does not change when a place changes | This is correct. The plan keeps a copy of the stops. |

## Quick quiz

1. Why do we save a copy of the stops?

   <details><summary>Answer</summary>So an old plan stays the same even if a place changes later.</details>

2. What does trip__owner mean?

   <details><summary>Answer</summary>Follow the link from the plan to its trip, then to the owner.</details>

3. Why use select_related?

   <details><summary>Answer</summary>To avoid a separate query for each row.</details>

---

Next: [Part 16](../part-16/README.md)
