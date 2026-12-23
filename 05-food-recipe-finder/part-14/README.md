# Part 14: Connect the Gemini AI

**Project:** AI Food Recipe Finder | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Ask Gemini for a new recipe idea, check it with our own rules, and use a demo idea when there is no key.

After this part you can:

- Keep an API key secret in .env
- Ask an AI for a JSON answer
- Never trust an AI answer without checking it

## The idea in simple words

Gemini is a creative guest cook. He has good ideas, but he may forget the allergy. So the head cook, our own Python code, reads his recipe before it reaches the table.

- **API key:** A password for a service. Never put it in code or on GitHub.
- **JSON schema:** A form that the AI must fill: title, minutes, ingredients, steps.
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

Open http://127.0.0.1:8000/find/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ideas.py`.
6. Show the idea and an allergy warning in `_result.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `recipes/services/ideas.py` | new |
| `recipes/templates/recipes/_result.html` | changed |
| `recipes/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`recipes/services/ideas.py`

```python
def get_idea(names, profile, index):
    """Returns (idea, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            idea = ask_gemini(build_prompt(names, profile))
            return check_idea(idea, profile, index), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_idea(names, profile, index), "demo"
```

- No key means demo mode.
- A network error, a wrong format or an unsafe food also ends in demo mode.

### The API call

`recipes/services/ideas.py`

```python
def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={
            "model": settings.GEMINI_MODEL, "input": prompt, "store": False,
            "response_format": {
                "type": "text", "mime_type": "application/json", "schema": SCHEMA,
            },
        },
        timeout=30,
    )
    response.raise_for_status()
    return json.loads(read_answer(response.json()))
```

- The key goes in a header, not in the address.
- `response_format` asks for JSON in the shape of our schema.

### Check the AI again

`recipes/services/ideas.py`

```python
def unsafe_foods(text, profile, index):
    """Known foods in the text that this user must not eat."""
    return [name for name, food in index.items() if not is_allowed(food, profile)
            and re.search(rf"(?<![a-z]){re.escape(name)}(s|es)?(?![a-z])", text.lower())]
```

- We look for every forbidden food in the title, ingredients and steps.
- If one is found, the idea is not shown.

## Expected output

- Without a key: a simple idea with a Demo mode badge
- With a key: a new recipe with a Written by Gemini AI badge
- The page works even when the internet is off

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

2. Why do we check the AI answer again?

   <details><summary>Answer</summary>AI can forget a rule, and a wrong allergen can hurt a person.</details>

3. What happens when the internet is off?

   <details><summary>Answer</summary>The app shows a demo idea and says Demo mode.</details>

---

Next: [Part 15](../part-15/README.md)
