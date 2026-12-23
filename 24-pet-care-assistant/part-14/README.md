# Part 14: Connect the Gemini AI

**Project:** Pet Care Assistant | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Show basic care tips from Gemini, or our own written tips when there is no key.

After this part you can:

- Keep an API key secret in .env
- Call an AI API from Python
- Set safe limits for an AI feature

## The idea in simple words

Asking the AI is like asking a friend who has read many pet books. The friend can give simple tips, but the friend is not a vet.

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

Open http://127.0.0.1:8000/pets/1/tips/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/tips.py` and `services/ai.py`.
6. Create the Care tips page and always show the vet note.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `pets/services/ai.py` | new |
| `pets/services/tips.py` | new |
| `pets/templates/pets/pet_detail.html` | changed |
| `pets/templates/pets/pet_tips.html` | new |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then our own tips

`pets/services/ai.py`

```python
def care_tips(pet, topic):
    """Returns (list of tips, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return split_tips(ask_gemini(build_prompt(pet, topic))), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return TIPS[(pet.species, topic)], "demo"
```

- No key means demo mode.
- Any network or answer problem also ends in demo mode.
- The page never crashes because of the AI.

### The API call

`pets/services/ai.py`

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

### A safe prompt

`pets/services/ai.py`

```python
def build_prompt(pet, topic):
    # We send only the kind, the breed and the age. No names and no notes.
    return (
        "Give 4 short, basic care tips in simple English.\n"
        f"Pet: {pet.get_species_display()}, age: {pet.age}\n"
        f"Breed: {pet.breed or 'not known'}\n"
        f"Topic: {dict(TOPICS)[topic]}\n"
        "Write one tip on each line, without numbers or Markdown. "
        "Do not name an illness, a medicine or a dose. "
        "If something can be dangerous, say that a vet must be asked."
    )
```

- The pet's name and notes are not sent.
- We forbid illnesses, medicines and doses.

## Expected output

- Without a key: our own tips with a Demo mode badge
- With a key: tips with a Written by Gemini AI badge
- The yellow note about the vet is always visible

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

3. Why can the user not ask about an illness?

   <details><summary>Answer</summary>A wrong answer could harm the pet. Only a vet can check an animal.</details>

---

Next: [Part 15](../part-15/README.md)
