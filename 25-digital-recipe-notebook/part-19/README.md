# Part 19: Testing and error pages

**Project:** Digital Recipe Notebook | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Before a big family function you cook a small sample and taste it. If the salt is wrong, you fix it now, not in front of 200 guests. Tests are that small sample.

- **Unit test:** Checks one small function, such as `show_amount`.
- **Test client:** A pretend browser that opens pages inside a test.
- **Mock:** A fake replacement, so tests never call the real Gemini API.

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
python manage.py test
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Write logic tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `notebook/templates/404.html` | new |
| `notebook/templates/500.html` | new |
| `notebook/tests.py` | changed |

## Code explained

### Test the main logic

`notebook/tests.py`

```python
def test_same_food_is_added_for_all_people(self):
    rows = combine(self.asha.planned_meals.all())
    items = {row["name"]: row["amount"] for row in rows}
    self.assertEqual(items, {"rice": "5 cup (1200 ml)", "onion": "2", "lemon": "2"})
```

- Pulao for 6 needs 3 cups, Lemon Rice for 4 needs 2 cups.
- The list must show 5 cups of rice.

### Test the security

`notebook/tests.py`

```python
def test_other_users_data_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("recipe_list")), "Secret Dal")
    for name in ["recipe_detail", "recipe_update", "recipe_delete", "recipe_ingredients"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
    shopping = ShoppingList.objects.create(owner=self.ravi, week=MONDAY)
    page = reverse("shopping_detail", args=[shopping.pk])
    self.assertEqual(self.client.get(page).status_code, 404)
```

- Asha must not open Ravi's recipe or shopping list.
- Every page of the recipe is checked.

### Test the API

`notebook/tests.py`

```python
def test_api_plans_a_meal(self):
    data = {"date": "2026-06-02", "meal": "lunch", "recipe": self.salad.pk, "servings": 3}
    self.assertEqual(self.client.post("/api/plan/", data).status_code, 201)
    self.assertEqual(self.asha.planned_meals.count(), 3)
    data["recipe"] = self.private.pk
    self.assertEqual(self.client.post("/api/plan/", data).status_code, 400)
```

- A correct request gives 201.
- Planning Ravi's private recipe gives 400.

## Expected output

- The terminal shows `Ran 17 tests` and `OK`
- Every test uses a temporary database, so your data is safe
- With `DEBUG = False`, a wrong address shows your own 404 page

![Part 19 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Found 0 test(s)` | Test names must start with `test_`. |
| Tests call the real service | Use `patch`, or keep the key empty in the test. |
| My 404 page is not showing | Django shows it only when `DEBUG = False`. |

## Quick quiz

1. Which command runs the tests?

   <details><summary>Answer</summary>python manage.py test</details>

2. Do tests change your real database?

   <details><summary>Answer</summary>No, Django creates a temporary one.</details>

3. Why do we mock the AI?

   <details><summary>Answer</summary>Tests must be fast, free and work without internet.</details>

---

Next: [Part 20](../part-20/README.md)
