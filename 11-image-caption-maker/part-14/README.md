# Part 14: Captions from Gemini AI

**Project:** Image Caption and Hashtag Maker | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Let Gemini look at the photo and write captions, and use our own sentences when there is no key or internet.

After this part you can:

- Send a photo to an AI API
- Ask for the answer as JSON
- Check the AI answer before using it

## The idea in simple words

Our ready sentences are like greeting cards from a shop. Gemini is like a friend who looks at your photo and writes a new card. If the friend is busy, the shop card still works.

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

Open http://127.0.0.1:8000/posts/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py`.
6. Show the source badge in `suggestion.html`.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send private photos.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `captions/services/ai.py` | new |
| `captions/templates/captions/post_detail.html` | changed |
| `captions/templates/captions/suggestion.html` | changed |
| `captions/views.py` | changed |
| `config/settings.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`captions/services/ai.py`

```python
def suggest(post, facts):
    """Returns (captions, hashtags, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": build_prompt(post)}
            answer = ask_gemini([question, photo_part(post.photo)], SCHEMA)
            return *check_answer(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    captions = make_captions(post.title, post.mood, facts)
    return captions, make_hashtags(post.topic, post.mood, facts), "demo"
```

- The question and the photo travel together.
- No key, no internet or a strange answer all end in demo mode.

### A clear and safe prompt

`captions/services/ai.py`

```python
def build_prompt(post):
    return (
        f"Write 3 different captions for this photo. Title: {post.title}. "
        f"Topic: {post.topic.name}. Mood: {post.get_mood_display()}. "
        "Use simple English and at most 20 words for each caption. "
        "Also give 8 short hashtags. Describe only what you can see. "
        "Do not guess the name, age, religion or caste of any person."
    )
```

- We send the topic and mood, so the captions fit.
- We ask the AI not to guess private things about people.

### Tell the AI the shape of the answer

`captions/services/ai.py`

```python
SCHEMA = {
    "type": "object",
    "properties": {
        "captions": {"type": "array", "items": {"type": "string"}},
        "hashtags": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["captions", "hashtags"],
}
```

- We want two lists: captions and hashtags.
- `check_answer` still checks everything, because an AI can make mistakes.

## Expected output

- Without a key: our own sentences with a Demo mode badge
- With a key: three captions about the real photo with a Written by Gemini AI badge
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

2. Why do we ask for JSON?

   <details><summary>Answer</summary>Python can read the lists directly and does not have to search in a long text.</details>

3. Does demo mode look at what is in the photo?

   <details><summary>Answer</summary>No. It uses only the title, topic, mood, light and colours.</details>

---

Next: [Part 15](../part-15/README.md)
