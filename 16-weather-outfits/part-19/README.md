# Part 19: Testing and error pages

**Project:** Weather-Based Outfit Recommender | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Before you go to an interview, you look in the mirror. A missing button is easy to fix at home, but not at the office door. Tests are the mirror for our code.

- **Unit test:** Checks one small function, such as the needed warmth.
- **Test client:** A pretend browser that opens pages inside a test.
- **Mock:** A fake replacement, so tests never call the real weather or Gemini service.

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

1. Write stylist tests first, because they are the easiest.
2. Add tests for sample, live and broken weather.
3. Test the demo tip and a fake Gemini answer.
4. Test pages, wrong forms and private data.
5. Add `404.html` and `500.html` in the templates folder.
6. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `outfits/templates/404.html` | new |
| `outfits/templates/500.html` | new |
| `outfits/tests.py` | changed |

## Code explained

### Test the logic

`outfits/tests.py`

```python
def test_rain_brings_boots_and_umbrella(self):
    self.assertEqual(self.names(RAINY), ["Shirt", "Trousers", "Rain Boots", "Umbrella"])
    self.assertEqual(make_outfits(self.items, RAINY, "office")[0]["score"], 100)
```

- A rainy day must bring boots and an umbrella.
- This perfect outfit must get 100.

### Test with fake weather

`outfits/tests.py`

```python
def test_live_answer_is_read(self, get):
    get.return_value.json.return_value = {
        "current": {"temperature_2m": 30.4, "apparent_temperature": 34.6},
        "daily": {"precipitation_probability_max": [55]},
    }
    now = weather.get_weather(city(), "live")
    self.assertEqual((now["temperature"], now["feels"], now["rain"], now["source"]),
                     (30, 35, 55, "live"))
```

- The fake answer has the same shape as the real one.
- We check that 34.6 becomes 35.

### Test the security

`outfits/tests.py`

```python
def test_other_users_item_is_hidden(self):
    self.assertNotContains(self.client.get(reverse("item_list")), "Secret Hat")
    for name in ["item_detail", "item_update", "item_delete"]:
        response = self.client.get(reverse(name, args=[self.private.pk]))
        self.assertEqual(response.status_code, 404)
```

- Asha must not see Ravi's private item.
- The list and three pages are checked.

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

3. Why do we mock the weather?

   <details><summary>Answer</summary>Tests must be fast and give the same result every day.</details>

---

Next: [Part 20](../part-20/README.md)
