# Part 14: Descriptions from Gemini AI

**Project:** Second-Hand Product Marketplace | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Let Gemini write an honest description from the facts and the photo, and use our own sentences when there is no key or internet.

After this part you can:

- Send text and a photo to an AI API
- Handle errors with a fallback
- Let the user check the AI text before saving

## The idea in simple words

Gemini is like a helper who writes the first draft of a letter. You read it, correct it and sign it. The letter is yours, so you are responsible.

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

Open http://127.0.0.1:8000/products/mine/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py`.
6. Write the `product_describe` view and `describe.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send private photos.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `market/services/ai.py` | new |
| `market/templates/market/describe.html` | new |
| `market/templates/market/product_detail.html` | changed |
| `market/urls.py` | changed |
| `market/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`market/services/ai.py`

```python
def write_description(product):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            parts = [{"type": "text", "text": build_prompt(product)}]
            photo = product.photos.first()
            if photo:
                parts.append(photo_part(photo.photo))
            return ask_gemini(parts)[:1000], "gemini"
        except (requests.RequestException, ValueError, OSError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_description(product), "demo"
```

- The photo is added only when there is one.
- No key, no internet or a missing file all end in demo mode.

### Ask for honest text

`market/services/ai.py`

```python
def build_prompt(product):
    lines = [f"{name}: {value}" for name, value in product_facts(product).items()]
    return (
        "Write an honest description for a second-hand item in simple English. "
        "Use 3 to 5 short sentences and no Markdown. "
        "Use only these facts and what you see in the photo. "
        "Do not invent a brand, bill or warranty. Mention damage that you see.\n"
        + "\n".join(lines)
    )
```

- The AI gets only public facts, never the contact.
- It must not invent a brand, bill or warranty.

### Nothing is saved yet

`market/views.py`

```python
form = ProductForm(instance=product, initial={"description": text})
```

- `initial` puts the new text into the edit form.
- The seller reads it first and then clicks Save.

## Expected output

- Without a key: our own sentences with a Demo mode badge
- With a key: a new text about the real photo with a Written by Gemini AI badge
- The old description stays until you click Save description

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

2. Why does the seller read the text before saving?

   <details><summary>Answer</summary>The AI can be wrong, and the buyer trusts the description.</details>

3. Which data do we never send to the AI?

   <details><summary>Answer</summary>The contact and the name of the seller.</details>

---

Next: [Part 15](../part-15/README.md)
