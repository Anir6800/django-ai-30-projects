# Part 15: Save plans and show history

**Project:** Weather-Based Outfit Recommender | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every plan with its weather, so users can look at good outfits again.

After this part you can:

- Save lists and dictionaries with JSONField
- Move shared logic to a service
- Build a history page

## The idea in simple words

People take a photo of an outfit that looked good at a wedding. Next time they do not start from zero. Our history page is that photo album.

- **JSONField:** One column that can keep Python lists and dictionaries, such as the weather.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Snapshot:** The plan keeps the weather of that moment. It does not change tomorrow.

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

Open http://127.0.0.1:8000/wear/ in your browser.

## Build it yourself, step by step

1. Create the `Plan` model and migrate.
2. Write `services/make_plan.py`.
3. Make the `wear` view save and redirect.
4. Add list, detail and delete pages.
5. Add History to the menu.

## Files in this part

| File | Status |
|---|---|
| `outfits/admin.py` | changed |
| `outfits/migrations/0004_plan.py` | new |
| `outfits/models.py` | changed |
| `outfits/services/make_plan.py` | new |
| `outfits/templates/outfits/base.html` | changed |
| `outfits/templates/outfits/plan_detail.html` | new |
| `outfits/templates/outfits/plan_list.html` | new |
| `outfits/templates/outfits/wear.html` | changed |
| `outfits/urls.py` | changed |
| `outfits/views.py` | changed |

## Code explained

### One function for the full job

`outfits/services/make_plan.py`

```python
def make_plan(user, city, occasion, source="live", only_mine=False):
    items = ClothingItem.objects.visible_to(user)
    if only_mine:
        items = items.filter(owner=user)
    weather = get_weather(city, source)
    outfits = make_outfits(items, weather, occasion)
    tip, tip_source = get_tip(outfits, weather, occasion)
    return Plan.objects.create(
        owner=user, city=city, occasion=occasion, only_mine=only_mine,
        weather=weather, outfits=outfits, tip=tip, tip_source=tip_source,
    )
```

- Clothes, weather, outfits, tip, save.
- Only clothes that the user may see are used.

### A very short view

`outfits/views.py`

```python
def wear(request):
    form = OutfitForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plan = make_plan(request.user, **form.cleaned_data)
        return redirect("plan_detail", pk=plan.pk)
    return render(request, "outfits/wear.html", {"form": form})
```

- All the work is in the service.
- Redirect to the saved plan.

### Open one plan

`outfits/views.py`

```python
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, pk=pk, owner=request.user)
    context = {"plan": plan, "weather": plan.weather, "outfits": plan.outfits,
               "tip": plan.tip, "tip_source": plan.tip_source}
    return render(request, "outfits/plan_detail.html", context)
```

- Only the owner can open it.
- Other users get a 404 page.

## Expected output

- After Show outfits you go to a saved plan
- History shows city, weather and best score
- Plans are still there after you log in again

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: outfits_plan` | Run `makemigrations` and `migrate`. |
| Plans of all users are visible | Use `request.user.plans`, not `Plan.objects.all()`. |
| An old link opens a 404 page | The item was deleted later. The saved plan keeps its name. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we save the weather too?

   <details><summary>Answer</summary>So the user can see why the outfit was chosen that day.</details>

3. Why is the logic in a service and not in the view?

   <details><summary>Answer</summary>So the API can use the same function.</details>

---

Next: [Part 16](../part-16/README.md)
