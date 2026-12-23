# Part 14: Connect the Gemini AI

**Project:** AI Book Recommendation Platform | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Ask Gemini to explain the best suggestion in friendly words, and use our own reasons when there is no key.

After this part you can:

- Keep an API key secret in .env
- Call an AI API from Python
- Handle errors with a fallback

## The idea in simple words

Our program is a quiet worker who finds the right shelf. Gemini is the friendly guide who tells you about the book. If the guide is on leave, the worker reads his own notes to you.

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

Open http://127.0.0.1:8000/suggest/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py`.
6. Show the note in `_result.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `books/services/ai.py` | new |
| `books/templates/books/_result.html` | changed |
| `books/views.py` | changed |
| `config/settings.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`books/services/ai.py`

```python
def get_note(items, liked_titles):
    """Returns (note, source). Source is "gemini" or "demo"."""
    if not items:
        return "", "demo"
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(items[0], liked_titles)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_note(items[0]), "demo"
```

- No key means demo mode.
- Any network or answer problem also ends in demo mode.

### The API call

`books/services/ai.py`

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

### A clear prompt

`books/services/ai.py`

```python
def build_prompt(item, liked_titles):
    # We send book titles and moods only. The user's name stays on our server.
    return (
        "You are a friendly librarian for college students in India.\n"
        f"Suggested book: {item['title']} by {item['author']} ({item['genre']})\n"
        f"Why our program chose it: {'; '.join(item['reasons'])}\n"
        f"Books the reader liked: {', '.join(liked_titles) or 'none yet'}\n"
        "Say in 3 short sentences why this reader may like the book. "
        "Do not tell the ending. Use simple English and plain text without Markdown."
    )
```

- Our program chooses the book. The AI only explains it.
- We ask it not to tell the ending.

## Expected output

- Without a key: our own reasons with a Demo mode badge
- With a key: a short text with a Written by Gemini AI badge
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

2. Who chooses the book, our program or the AI?

   <details><summary>Answer</summary>Our program. The AI only explains the choice.</details>

3. Do we send the user's name to Gemini?

   <details><summary>Answer</summary>No. Only book titles, genres and moods.</details>

---

Next: [Part 15](../part-15/README.md)
