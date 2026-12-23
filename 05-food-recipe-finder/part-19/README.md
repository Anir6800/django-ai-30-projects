# Part 19: Testing and error pages

**Project:** AI Food Recipe Finder | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Before a wedding dinner, the cook tastes every dish. Tests taste every part of our app, so no guest finds the problem first.

- **Unit test:** Checks one small function, such as the recipe finder.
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

1. Write finder tests first, because they are the easiest.
2. Add tests for demo mode, a good AI answer and an unsafe AI answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `recipes/templates/404.html` | new |
| `recipes/templates/500.html` | new |
| `recipes/tests.py` | changed |

## Code explained

### Test the safety rule

`recipes/tests.py`

```python
def test_allergy_hides_known_and_unknown_food(self):
    self.profile.allergies = ["peanut"]
    nuts = recipe("A", ["rice", "groundnut"])
    strange = recipe("B", ["rice", "magic powder"])
    found = self.find("rice", nuts, strange)
    self.assertEqual(found["results"], [])
    self.assertEqual((found["hidden"]["allergy"], found["hidden"]["unknown"]), (1, 1))
```

- One recipe has a peanut under another name.
- One recipe has a food we do not know. Both must be hidden.

### Test a wrong AI answer

`recipes/tests.py`

```python
def test_unsafe_gemini_answer_is_not_used(self, post):
    bad = {**self.good, "steps": ["Add roasted groundnuts on top."]}
    post.return_value.json.return_value = fake_answer(bad)
    with self.assertLogs("recipes.services.ideas", "WARNING"):
        self.assertEqual(ideas.get_idea(["rice"], self.profile, INDEX)[1], "demo")
```

- The fake AI adds groundnuts for a user with a peanut allergy.
- The app must use the demo idea.

### Test the full flow

`recipes/tests.py`

```python
def test_search_is_saved_and_private(self):
    response = self.client.post(reverse("find"), {"ingredients": "rice"}, follow=True)
    self.assertContains(response, "50%")
    self.assertNotContains(response, "Secret Rice")
    self.client.force_login(self.ravi)
    page = reverse("search_detail", args=[FoodSearch.objects.get().pk])
    self.assertEqual(self.client.get(page).status_code, 404)
```

- The test sends the form like a browser.
- Then another user tries to open the result.

## Expected output

- The terminal shows `Ran 18 tests` and `OK`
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

3. Why do we test the allergy rule so carefully?

   <details><summary>Answer</summary>A mistake there can hurt a real person.</details>

---

Next: [Part 20](../part-20/README.md)
