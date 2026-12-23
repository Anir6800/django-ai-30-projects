# Part 14: A second opinion from Gemini AI

**Project:** Image-Based Plant Identifier | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Ask Gemini to look at the leaf photo, and compare the two closest plants ourselves when there is no key or internet.

After this part you can:

- Send a photo to an AI API
- Ask for the answer as JSON
- Handle errors with a fallback

## The idea in simple words

For a big decision you ask two people. Our points are the first opinion and Gemini is the second. If they do not agree, look at the plant again.

- **API key:** A password for a service. Never put it in code or on GitHub.
- **Vision AI:** An AI model that can read a photo together with a written question.
- **Fallback:** A second plan that keeps the app working when the first one fails.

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

Open http://127.0.0.1:8000/leaves/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py`.
6. Show the opinion in `result.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send private photos.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `plantid/services/ai.py` | new |
| `plantid/templates/plantid/leaf_detail.html` | changed |
| `plantid/templates/plantid/result.html` | changed |
| `plantid/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`plantid/services/ai.py`

```python
def get_opinion(leaf, matches):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": PROMPT}
            answer = ask_gemini([question, photo_part(leaf.photo)], SCHEMA)
            return read_opinion(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_opinion(matches), "demo"
```

- The question and the photo travel together.
- No key, no internet or a strange answer all end in demo mode.

### A careful prompt

`plantid/services/ai.py`

```python
PROMPT = (
    "Look at the leaf in this photo. Which common plant in India can it be? "
    "Give the name, the reason that you see in the photo and one similar plant. "
    "Use simple English. Do not say that you are certain. "
    "Do not say that the plant is safe to eat or useful as medicine. "
    "If you cannot see a leaf, set leaf_visible to false."
)
```

- We ask for a possible plant, not a certain one.
- The AI must not say that a plant is safe to eat.

### Demo mode: find the differences

`plantid/services/ai.py`

```python
for key, name in NAMES.items():
    if getattr(first, key) != getattr(second, key):
        one = getattr(first, f"get_{key}_display")().lower()
        two = getattr(second, f"get_{key}_display")().lower()
        lines.append(f"Check the {name}. {first.name}: {one}. {second.name}: {two}.")
```

- We compare the five facts of the two closest plants.
- The user knows exactly what to check on the real leaf.

## Expected output

- Without a key: the differences between the two closest plants with a Demo mode badge
- With a key: a possible plant, a reason and a similar plant with a Written by Gemini AI badge
- The points stay the same in both cases

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Demo mode is still showing with a key | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| `404` from Gemini | The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`. |
| The key was uploaded to GitHub | Delete that key in Google AI Studio immediately and make a new one. |

## Quick quiz

1. Why is the key in .env?

   <details><summary>Answer</summary>To keep it out of the code and GitHub.</details>

2. Why do we not ask the AI if a plant can be eaten?

   <details><summary>Answer</summary>The AI can be wrong, and a wrong plant can be poisonous.</details>

3. What does demo mode use for its text?

   <details><summary>Answer</summary>The leaf facts of the two closest plants in our own list.</details>

---

Next: [Part 15](../part-15/README.md)
