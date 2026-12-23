# Part 14: Read the photo with Gemini AI

**Project:** Smart Lost-and-Found Matcher | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Let Gemini look at the photo and suggest the details, with a demo mode for when there is no key or internet.

After this part you can:

- Send a photo to an AI API
- Ask for the answer as JSON
- Check the AI answer before using it

## The idea in simple words

Gemini is like a helper at the counter who looks at the item and fills the form in pencil. You still read the form, correct it and sign it.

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

Open http://127.0.0.1:8000/items/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py`.
6. Add the `item_describe` view and `describe.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send private photos.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `lostfound/services/ai.py` | new |
| `lostfound/services/photos.py` | changed |
| `lostfound/templates/lostfound/describe.html` | new |
| `lostfound/templates/lostfound/item_detail.html` | changed |
| `lostfound/urls.py` | changed |
| `lostfound/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`lostfound/services/ai.py`

```python
def describe_photo(item):
    """Returns (details, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": PROMPT}
            answer = ask_gemini([question, photo_part(item.photo)], SCHEMA)
            return check_details(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_details(item), "demo"
```

- The photo and the question travel together.
- No key, no internet or a strange answer all end in demo mode.
- Only the error type is logged, never the photo or the key.

### The photo as text

`lostfound/services/ai.py`

```python
def photo_part(photo):
    """The photo as text (base64), because JSON cannot carry a file."""
    with photo.open("rb") as file:
        data = base64.b64encode(file.read()).decode()
    return {"type": "image", "data": data, "mime_type": "image/jpeg"}
```

- JSON can hold only text, so the photo becomes base64 text.
- We send the small clean copy, not the original.

### Never trust the answer blindly

`lostfound/services/ai.py`

```python
def check_details(details):
    """AI answers can be wrong, so we accept only the values that our form knows."""
    if (not isinstance(details, dict)
            or details.get("category") not in dict(CATEGORIES)
            or details.get("colour") not in dict(COLOURS)
            or not str(details.get("description") or "").strip()):
        raise ValueError("Unexpected answer")
    details["description"] = str(details["description"]).strip()[:500]
    return {key: details[key] for key in SCHEMA["required"]}
```

- The category and colour must be in our own lists.
- Anything unexpected becomes a `ValueError`, and demo mode takes over.

## Expected output

- Without a key: the colour is read by Pillow and a Demo mode badge is shown
- With a key: category, colour and description come with a Written by Gemini AI badge
- Nothing changes until you press Save these details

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

2. Why do we check the AI answer?

   <details><summary>Answer</summary>It can be wrong or in another format, and our form knows only some values.</details>

3. What does demo mode really read from the photo?

   <details><summary>Answer</summary>Only the main colour in the middle. It does not know what the item is.</details>

---

Next: [Part 15](../part-15/README.md)
