# Part 19: Testing and error pages

**Project:** Online Skill Exchange | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the two-way score.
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

1. Write matcher tests first, because they are the easiest.
2. Add tests for demo mode and a fake Gemini answer.
3. Test pages, login rules and private chats.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `exchange/templates/404.html` | new |
| `exchange/templates/500.html` | new |
| `exchange/tests.py` | changed |

## Code explained

### Test the logic

`exchange/tests.py`

```python
def test_harmonic_mean(self):
    self.assertEqual(two_way(1, 1), 1)
    self.assertAlmostEqual(two_way(0.5, 1), 0.67, places=2)
```

- Two full sides give 1.
- `assertAlmostEqual` is used for decimal numbers.

### Test the security

`exchange/tests.py`

```python
def test_stranger_cannot_read_chat(self):
    exchange = self.send()
    self.client.force_login(self.zoya)
    for name in ["request_detail", "new_messages", "request_status"]:
        response = self.client.get(reverse(name, args=[exchange.pk]))
        self.assertEqual(response.status_code, 404)
```

- Zoya tries three addresses of a private chat.
- Each one must reply with 404.

### Test the full flow

`exchange/tests.py`

```python
def test_chat_opens_only_after_accept(self):
    exchange = self.send()
    chat = reverse("request_detail", args=[exchange.pk])
    self.client.post(chat, {"text": "Too early"})
    self.assertEqual(Message.objects.count(), 1)
    self.answer(exchange, self.asha, "accept")  # the sender cannot accept
    self.assertEqual(exchange.status, "pending")
    self.answer(exchange, self.ravi, "accept")
    self.client.post(chat, {"text": "Saturday is fine"})
    self.assertEqual(Message.objects.count(), 2)
```

- A message before Accept is not saved.
- The sender cannot accept their own request.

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
