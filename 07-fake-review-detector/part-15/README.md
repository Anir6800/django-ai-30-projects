# Part 15: Save results and ask Gemini

**Project:** Fake Product Review Detector | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every check in a history page and add a second opinion from Gemini, with a demo answer when there is no key.

After this part you can:

- Save lists with JSONField
- Call an AI API with a secret key
- Handle errors with a fallback

## The idea in simple words

A doctor keeps your report in a file and sometimes asks a second doctor. If the second doctor does not pick up the phone, the first report is still useful.

- **API key:** A password for a service. Keep it in `.env`, never in code or on GitHub.
- **Fallback:** A second plan that keeps the app working when the first one fails.
- **JSONField:** One column that can keep a Python list, such as our signs.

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

Open http://127.0.0.1:8000/check/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`, and copy `.env.example` to `.env`.
2. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
3. Create the `Check` model and migrate.
4. Write `services/ai.py` and `services/checker.py`.
5. Make the check page save and redirect.
6. Add the history, result and delete pages.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `requirements.txt` | changed |
| `reviews/admin.py` | changed |
| `reviews/migrations/0003_check.py` | new |
| `reviews/models.py` | changed |
| `reviews/services/ai.py` | new |
| `reviews/services/checker.py` | new |
| `reviews/templates/reviews/_result.html` | changed |
| `reviews/templates/reviews/base.html` | changed |
| `reviews/templates/reviews/check.html` | changed |
| `reviews/templates/reviews/check_detail.html` | new |
| `reviews/templates/reviews/check_list.html` | new |
| `reviews/urls.py` | changed |
| `reviews/views.py` | changed |

## Code explained

### Try Gemini, then demo

`reviews/services/ai.py`

```python
def get_opinion(review, signs):
    """Returns (opinion text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(review)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_opinion(signs), "demo"
```

- No key means demo mode.
- Any network or answer problem also ends in demo mode.
- The page never crashes because of the AI.

### The API call

`reviews/services/ai.py`

```python
def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False},
        timeout=30,
    )
    response.raise_for_status()
    return read_answer(response.json())
```

- The key goes in a header, not in the address.
- `timeout` stops us from waiting forever.
- `store: False` asks Google not to keep the chat for later use.

### One function for the full job

`reviews/services/checker.py`

```python
def run_check(user, review):
    others = Review.objects.visible_to(user).exclude(pk=review.pk)
    texts = others.values_list("text", flat=True)[:500]
    signs = find_signs(review.text, review.rating, texts)
    rule_score, model_score = add_points(signs), predict(review.text)
    opinion, source = get_opinion(review, signs)
    return Check.objects.create(
        owner=user, review=review, signs=signs,
        rule_score=rule_score, model_score=model_score,
        score=join_scores(rule_score, model_score),
        opinion=opinion, opinion_source=source,
    )
```

- Rules, model, opinion, save.
- The API will use the same function on Day 18.

## Expected output

- After a check you go to a saved result page
- Without a key the second opinion has a Demo mode badge
- History lists every check with its score

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Demo mode is still showing with a key | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| `404` from Gemini | The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`. |
| The key was uploaded to GitHub | Delete that key in Google AI Studio immediately and make a new one. |

## Quick quiz

1. Why is the key in .env?

   <details><summary>Answer</summary>To keep it out of the code and GitHub.</details>

2. Why does the prompt say the review is data?

   <details><summary>Answer</summary>A review could contain text that tries to give orders to the AI.</details>

3. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

---

Next: [Part 16](../part-16/README.md)
