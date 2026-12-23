# Part 19: Testing and error pages

**Project:** Personal Expense Insight Tool | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the monthly calculation.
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

1. Write tests for the monthly calculation first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `expenses/templates/404.html` | new |
| `expenses/templates/500.html` | new |
| `expenses/tests.py` | changed |

## Code explained

### Test the logic

`expenses/tests.py`

```python
def test_change_from_last_month(self):
    data = month_insights(self.asha, NOVEMBER)
    self.assertEqual((data["total"], data["previous"], data["change"]), (500, 100, 400))
```

- November has 150 + 350 = 500 and October has 100.
- That is 400% more.

### Test both sides

`expenses/tests.py`

```python
def test_unusual_expense(self):
    found = month_insights(self.asha, NOVEMBER)["unusual"]
    self.assertEqual([item["note"] for item in found], ["Birthday party"])
    # Ravi has only one expense, so we cannot say what is usual for him.
    self.assertEqual(month_insights(self.ravi, NOVEMBER)["unusual"], [])
```

- Asha's party must be found.
- Ravi has too few expenses, so nothing may be found.

### Test the security

`expenses/tests.py`

```python
def test_other_users_expense_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("expense_list")), "Secret gift")
    for name in ["expense_detail", "expense_update", "expense_delete"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's gift.
- The list, detail, edit and delete pages are all checked.

## Expected output

- The terminal shows `Ran 18 tests` and `OK`
- Every test uses a temporary database, so your data is safe
- With `DEBUG = False`, a wrong address shows your own 404 page

![Part 19 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Found 0 test(s)` | Test names must start with `test_`. |
| Tests call the real AI | Use `patch` or set the key to empty in the test. |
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
