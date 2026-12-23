# Part 14: Connect the Gemini AI

**Project:** AI Fitness Workout Generator | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Ask Gemini for short, kind motivation and tips, and use ready sentences when there is no key.

After this part you can:

- Keep an API key secret in .env
- Call an AI API from Python
- Handle errors with a fallback

## The idea in simple words

Calling an API is like phoning an expert. You ask a clear question and wait for the reply. If nobody picks up, you use your own notes, which is our demo mode.

- **API key:** A password for a service. Never put it in code or on GitHub.
- **Prompt:** The instruction we send to the AI. Clear prompts give better answers.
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

Open http://127.0.0.1:8000/planner/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py` with a word check.
6. Add the Get tips for my week button.
7. Privacy: on the free plan, Google may use what you send. Never send health data or names.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `fitness/services/ai.py` | new |
| `fitness/templates/fitness/_tips.html` | new |
| `fitness/templates/fitness/planner.html` | changed |
| `fitness/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`fitness/services/ai.py`

```python
def get_tips(profile):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return check(ask_gemini(build_prompt(profile))), "gemini"
        except (requests.RequestException, ValueError) as error:
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_tips(profile), "demo"
```

- No key means demo mode.
- `check` stops answers with words that do not belong here.

### The API call

`fitness/services/ai.py`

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

### A clear and private prompt

`fitness/services/ai.py`

```python
def build_prompt(profile):
    # Sore areas are health data. They are never sent.
    return (
        "Write one friendly sentence of motivation and three short tips for a weekly "
        "movement plan.\n"
        f"Goal: {profile.get_goal_display()}. Level: {profile.get_level_display()}. "
        f"{profile.days} days a week, {profile.minutes} minutes a day.\n"
        "Rules: simple English, under 90 words, plain text, each tip on its own line. "
        "Say that rest and skipping a day are fine. Do not write about weight, body "
        "shape, food or medicine. Give no medical advice and make no promises."
    )
```

- Sore areas are never sent to the AI.
- The rules forbid weight, food and medical advice.

## Expected output

- Without a key: tips with a Demo mode badge
- With a key: tips with a Written by Gemini AI badge
- The plan itself is always made by our own rules

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Demo mode is still showing with a key | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| `404` from Gemini | The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`. |
| The key was uploaded to GitHub | Delete that key in Google AI Studio immediately and make a new one. |

## Quick quiz

1. Why does the AI not choose the exercises?

   <details><summary>Answer</summary>Our rules can be tested. An AI answer could ignore a sore knee.</details>

2. Why do we check the answer?

   <details><summary>Answer</summary>The AI can ignore our rules, so we look for words we do not want.</details>

3. Why are sore areas not sent?

   <details><summary>Answer</summary>They are health data and the AI does not need them for general tips.</details>

---

Next: [Part 15](../part-15/README.md)
