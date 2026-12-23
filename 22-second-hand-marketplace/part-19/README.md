# Part 19: Testing and error pages

**Project:** Second-Hand Product Marketplace | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the fair price.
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

1. Write the logic tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private data.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `market/templates/404.html` | new |
| `market/templates/500.html` | new |
| `market/tests.py` | changed |

## Code explained

### Test the logic

`market/tests.py`

```python
def test_half_price_items_give_half_price(self):
    result = fair_price(self.item(2000, original=4000), [self.item(500)] * 3)
    self.assertEqual((result["low"], result["high"]), (1800, 2200))
    self.assertEqual((result["share"], result["verdict"]), (50, "fair"))
```

- Three items cost half of their new price.
- So the fair price of a 4,000 rupee item is near 2,000.

### Test the rules

`market/tests.py`

```python
def test_wrong_turn_and_wrong_amount(self):
    with self.assertRaises(offers.OfferError):
        offers.accept(self.offer, self.ravi)  # the buyer cannot accept his own offer
    with self.assertRaises(offers.OfferError):
        offers.counter(self.offer, self.asha, 5000)
```

- The test expects an error.
- If the error does not come, the test fails.

### Test the privacy

`market/tests.py`

```python
def test_third_user_cannot_open_the_offer(self):
    self.client.force_login(self.meena)
    self.assertEqual(self.client.get(self.url).status_code, 404)
```

- Meena is not the buyer and not the seller.
- She must get a 404.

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
