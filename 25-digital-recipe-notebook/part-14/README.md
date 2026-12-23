# Part 14: Connect the Gemini AI

**Project:** Digital Recipe Notebook | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Suggest one more meal that uses the food you already buy, with Gemini or with your own notebook.

After this part you can:

- Keep an API key secret in .env
- Call an AI API from Python
- Handle errors with a fallback

## The idea in simple words

You show your vegetable bag to a neighbour and ask: what else can I cook with this? If the neighbour is not at home, you open your own notebook and look. That is our demo mode.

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

Open http://127.0.0.1:8000/plan/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ideas.py`.
6. Add the `plan_idea` view and a button in `plan.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `notebook/services/ideas.py` | new |
| `notebook/templates/notebook/plan.html` | changed |
| `notebook/urls.py` | changed |
| `notebook/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then the notebook

`notebook/services/ideas.py`

```python
def get_idea(names, recipes):
    """Returns (idea text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(names)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_idea(names, recipes), "demo"
```

- No key means demo mode.
- Any network or answer problem also ends in demo mode.

### The API call

`notebook/services/ideas.py`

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

### A real demo mode

`notebook/services/ideas.py`

```python
def demo_idea(names, recipes):
    """Finds the recipe in the notebook that shares the most food with the list."""
    have = {word_key(name) for name in names}
    best, best_share, best_foods = None, 0, []
    for recipe in recipes:
        foods = [item.name for item in recipe.ingredients.all()]
        shared = [name for name in foods if word_key(name) in have]
        if foods and len(shared) / len(foods) > best_share:
            best, best_share, best_foods = recipe, len(shared) / len(foods), foods
```

- For each recipe we count the foods that are already on the list.
- The recipe with the biggest share wins.

## Expected output

- Without a key: a recipe from the notebook with a Demo mode badge
- With a key: a new dish with a Written by Gemini AI badge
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

2. What do we send to Gemini?

   <details><summary>Answer</summary>Only the food names from the shopping list.</details>

3. How does demo mode choose a dish?

   <details><summary>Answer</summary>It takes the recipe that shares the biggest part of its food with the list.</details>

---

Next: [Part 15](../part-15/README.md)
