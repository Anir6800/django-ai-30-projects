# Part 14: A second look with Gemini AI

**Project:** Plant Disease Identifier | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Ask Gemini to look at the leaf photo, and use our own care tips when there is no key or internet.

After this part you can:

- Send a photo to an AI API
- Ask for the answer as JSON
- Handle errors with a fallback

## The idea in simple words

After your own first look, you send the photo to a friend who knows many plants. His answer helps, but he is not at the field, so he can also be wrong.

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
6. Show the advice in `_result.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send private photos.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `plantcare/services/ai.py` | new |
| `plantcare/templates/plantcare/_result.html` | changed |
| `plantcare/templates/plantcare/leaf_detail.html` | changed |
| `plantcare/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`plantcare/services/ai.py`

```python
def get_advice(leaf, result, diseases):
    """Returns (advice text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": build_prompt(leaf.crop.name)}
            answer = ask_gemini([question, photo_part(leaf.photo)], SCHEMA)
            return read_opinion(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_advice(result, diseases), "demo"
```

- The question and the photo travel together.
- No key, no internet or a strange answer all end in demo mode.

### A careful prompt

`plantcare/services/ai.py`

```python
def build_prompt(crop):
    return (
        f"The photo should show a leaf of this crop: {crop}. "
        "Name one possible problem, or write 'no visible problem'. "
        "Give the reason you see in the photo and safe first steps, in simple English. "
        "Do not name chemicals or doses. Do not say that you are certain. "
        "If you cannot see a leaf, set leaf_visible to false."
    )
```

- We ask for a possible problem, not a final answer.
- We do not allow chemicals or doses, because a wrong dose is dangerous.

### The photo as text

`plantcare/services/ai.py`

```python
def photo_part(photo):
    """The photo as text (base64), because JSON cannot carry a file."""
    with photo.open("rb") as file:
        data = base64.b64encode(file.read()).decode()
    return {"type": "image", "data": data, "mime_type": "image/jpeg"}
```

- JSON can hold only text, so the photo becomes base64 text.
- We send the small clean copy, not the original.

## Expected output

- Without a key: tips from our own disease list with a Demo mode badge
- With a key: a possible problem, a reason and first steps with a Written by Gemini AI badge
- The colour result stays the same in both cases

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

2. Why do we forbid chemicals and doses in the prompt?

   <details><summary>Answer</summary>The AI can be wrong, and a wrong chemical can harm people and crops.</details>

3. What does demo mode use for its tips?

   <details><summary>Answer</summary>The colour result and the care text in our own database.</details>

---

Next: [Part 15](../part-15/README.md)
