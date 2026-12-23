# Part 14: Saving tips with Gemini

**Project:** Personal Expense Insight Tool | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Ask Gemini for saving tips, send only totals, and use our own rules when there is no key or internet.

After this part you can:

- Keep an API key secret in .env
- Send as little private data as possible
- Handle errors with a fallback

## The idea in simple words

You ask a clever friend how to save money. You tell the friend the totals, but not every single thing you bought. We treat the AI in the same way.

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

Open http://127.0.0.1:8000/insights/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/tips.py` and `services/ai.py`.
6. Add a Get saving tips button and show the source.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `expenses/services/ai.py` | new |
| `expenses/services/tips.py` | new |
| `expenses/static/expenses/style.css` | changed |
| `expenses/templates/expenses/_result.html` | changed |
| `expenses/templates/expenses/insights.html` | changed |
| `expenses/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`expenses/services/ai.py`

```python
def saving_tips(data):
    """Returns (tips, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(data)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return rule_tips(data), "demo"
```

- No key means demo mode.
- Demo mode uses our own rules.
- The page never crashes because of the AI.

### The API call

`expenses/services/ai.py`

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

### Only totals in the prompt

`expenses/services/ai.py`

```python
def build_prompt(data):
    """Only totals are sent. Notes such as "Medicine" never leave our server."""
    lines = [
        f"{row['name']}: {row['total']:.0f} rupees, last month {row['previous']:.0f}, "
        f"budget {row['budget'] or 'not set'}"
        for row in data["categories"]
    ]
    return (
        "You help a college student in India to save money. "
        "Write 3 short and kind tips in simple English. "
        "Write one tip on each line and start it with '- '. "
        "Use only the numbers below. Do not give advice about loans or investments. "
        "Do not use Markdown.\n" + "\n".join(lines)
    )
```

- Names of things you bought are not sent.
- We also say what the AI must not do.

## Expected output

- Without a key: tips from our rules with a Demo mode badge
- With a key: tips with a Written by Gemini AI badge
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

2. Why do we send only totals to the AI?

   <details><summary>Answer</summary>Notes can be very private, for example medicine.</details>

3. Why do we call the AI only on POST?

   <details><summary>Answer</summary>So opening or refreshing the page does not use the AI again.</details>

---

Next: [Part 15](../part-15/README.md)
