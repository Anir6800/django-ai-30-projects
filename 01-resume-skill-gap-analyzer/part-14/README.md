# Part 14: Connect the Gemini AI

**Project:** AI Resume Skill-Gap Analyzer | **Day 14 of 21** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Ask Gemini for a learning plan, and use a demo answer when there is no key or internet.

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

Open http://127.0.0.1:8000/analyze/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py`.
6. Show the advice in `_result.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `analyzer/services/ai.py` | new |
| `analyzer/static/analyzer/style.css` | changed |
| `analyzer/static/analyzer/wait.js` | new |
| `analyzer/templates/analyzer/_result.html` | changed |
| `analyzer/templates/analyzer/analyze.html` | changed |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/views.py` | changed |
| `config/settings.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`analyzer/services/ai.py`

```python
def get_advice(job_title, result):
    """Returns (advice text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return check_plan(ask_gemini(build_prompt(job_title, result))), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_advice(job_title, result), "demo"
```

- No key means demo mode.
- Any network or answer problem also ends in demo mode.
- The page never crashes because of the AI.

### The API call

`analyzer/services/ai.py`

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

`analyzer/services/ai.py`

```python
def build_prompt(job_title, result):
    # Only skill names are sent. The resume itself stays on our server.
    return (
        "You are a friendly career mentor for college students in India.\n"
        f"Target job: {job_title}\n"
        f"Skills the student has: {', '.join(result['matched']) or 'none'}\n"
        f"Missing skills: {', '.join(result['missing']) or 'none'}\n"
        "Write a 4-week learning plan in simple English. Write exactly 4 lines. "
        "Start them with Week 1:, Week 2:, Week 3: and Week 4:. In each line "
        "name one skill, what to learn and one small thing to build. "
        "Use plain text without Markdown."
    )
```

- We send skill names, not the resume.
- We ask for exactly four lines, so `check_plan` can test the answer.

## Expected output

- Without a key: a week-by-week plan with the label Demo answer
- With a key: a plan with the label Gemini answer
- The page works even when the internet is off

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Demo answer is still showing with a key | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| `404` from Gemini | The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`. |
| The key was uploaded to GitHub | Delete that key in Google AI Studio immediately and make a new one. |

## Quick quiz

1. Why is the key in .env?

   <details><summary>Answer</summary>To keep it out of the code and GitHub.</details>

2. What is a fallback?

   <details><summary>Answer</summary>A second plan used when the first one fails.</details>

3. Why do we send only skill names to the AI?

   <details><summary>Answer</summary>To protect the private details in the resume.</details>

---

Next: [Part 15](../part-15/README.md)
