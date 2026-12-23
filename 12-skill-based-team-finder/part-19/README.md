# Part 19: Testing and error pages

**Project:** Skill-Based Team Finder | **Day 19 of 20** | Slides: `lesson-19.pptx` | Task: `TASK.txt`

## Goal

Write automatic tests for the main features and add friendly error pages.

After this part you can:

- Write tests for logic and pages
- Test security rules
- Create 404 and 500 pages

## The idea in simple words

Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.

- **Unit test:** Checks one small function, such as the matcher.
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
3. Test pages, login rules and private contact details.
4. Add `404.html` and `500.html` in the templates folder.
5. Run `python manage.py test`.

## Files in this part

| File | Status |
|---|---|
| `teams/templates/404.html` | new |
| `teams/templates/500.html` | new |
| `teams/tests.py` | changed |

## Code explained

### Test the logic

`teams/tests.py`

```python
def test_jaccard(self):
    self.assertEqual(jaccard(["web", "ai"], ["web", "games"]), 1 / 3)
    self.assertEqual(jaccard([], []), 0)
```

- The name says what is tested.
- `assertEqual` compares the real and expected answers.

### Test the security

`teams/tests.py`

```python
def test_stranger_cannot_answer(self):
    invite = self.send()
    self.client.force_login(self.zoya)
    url = reverse("invite_answer", args=[invite.pk])
    response = self.client.post(url, {"answer": "accept"})
    self.assertEqual(response.status_code, 404)
```

- Zoya tries to answer Ravi's invite.
- The app must reply with 404.

### Test the full flow

`teams/tests.py`

```python
def test_accept_shares_contact_and_skills(self):
    invite = self.send()
    self.assertNotContains(self.client.get(reverse("invite_list")), "90000 00002")
    self.client.force_login(self.ravi)
    self.client.post(reverse("invite_answer", args=[invite.pk]), {"answer": "accept"})
    self.assertContains(self.client.get(reverse("invite_list")), "asha@example.com")
    self.client.force_login(self.asha)
    self.assertContains(self.client.get(reverse("invite_list")), "90000 00002")
    self.assertEqual(self.idea.missing_skills(), {"SQL"})
```

- The contact is hidden before Ravi accepts.
- After that, both see the contact and Django is no longer missing.

## Expected output

- The terminal shows `Ran 17 tests` and `OK`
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
