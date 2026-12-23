# Part 14: Explain the code with Gemini

**Project:** Code Explanation and Debug Tool | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Explain a program in simple words with Gemini, and use our own explainer when there is no key or internet.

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

Open http://127.0.0.1:8000/check/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Write `services/explain.py` for demo mode.
5. Write `services/ai.py`.
6. Show the explanation in `_result.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `codehelper/services/ai.py` | new |
| `codehelper/services/explain.py` | new |
| `codehelper/templates/codehelper/_result.html` | changed |
| `codehelper/views.py` | changed |
| `config/settings.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`codehelper/services/ai.py`

```python
def get_explanation(code, tree, problems):
    """Returns (explanation, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(code, problems)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_explanation(tree), "demo"
```

- No key means demo mode.
- Any network or answer problem also ends in demo mode.
- The page never crashes because of the AI.

### The API call

`codehelper/services/ai.py`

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

### Demo mode: our own explainer

`codehelper/services/explain.py`

```python
if isinstance(node, ast.For):
    return f"repeats the block once for every {show(node.target)} in {show(node.iter)}."
if isinstance(node, ast.While):
    return f"repeats the block while this is true: {show(node.test)}."
if isinstance(node, ast.If):
    return f"checks if this is true: {show(node.test)}."
```

- Each kind of tree part gets one simple sentence.
- `show` turns a part of the tree back into code text.

## Expected output

- Without a key: a line-by-line explanation with a Demo mode badge
- With a key: a text with a Written by Gemini AI badge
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

2. What is a fallback?

   <details><summary>Answer</summary>A second plan used when the first one fails.</details>

3. Why does the prompt say the code is data?

   <details><summary>Answer</summary>A comment in the code could try to give orders to the AI.</details>

---

Next: [Part 15](../part-15/README.md)
