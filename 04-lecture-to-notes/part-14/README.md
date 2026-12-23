# Part 14: Transcript and notes from Gemini AI

**Project:** Voice Lecture-to-Notes Converter | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Send audio to Gemini for a transcript, ask for notes as JSON, and use demo mode when there is no key.

After this part you can:

- Send an audio file to an AI API
- Ask for an answer in a fixed JSON shape
- Check the answer and handle errors

## The idea in simple words

Calling an API is like phoning an expert. You ask a clear question and wait for the reply. If nobody picks up, you use your own notes, which is our demo mode.

- **Base64:** A way to write a file as text, so it fits inside JSON.
- **JSON schema:** A description of the exact answer shape we want.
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

Open http://127.0.0.1:8000/lectures/upload/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py`.
6. Add the Make transcript button and the source labels.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `lectures/migrations/0004_transcript_source.py` | new |
| `lectures/models.py` | changed |
| `lectures/services/ai.py` | new |
| `lectures/templates/lectures/_notes.html` | changed |
| `lectures/templates/lectures/lecture_detail.html` | changed |
| `lectures/urls.py` | changed |
| `lectures/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Try Gemini, then demo

`lectures/services/ai.py`

```python
def get_notes(text):
    """Returns (notes, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_for_notes(text), "gemini"
        except (requests.RequestException, ValueError) as error:
            log_problem(error)
    return make_notes(text), "demo"
```

- No key means demo mode, which is our own `make_notes`.
- Any network or answer problem also ends in demo mode.
- The page always shows which one was used.

### Send the audio

`lectures/services/ai.py`

```python
def transcribe(audio):
    with audio.open("rb") as file:
        data = file.read()
    return ask_gemini([
        {"type": "text", "text": "Write down the words spoken in this audio."},
        {"type": "audio", "data": base64.b64encode(data).decode(),
         "mime_type": audio_type(audio.name, data[:12])},
    ])
```

- The request has two parts: an instruction and the audio.
- `b64encode` turns the file into text.

### The API call

`lectures/services/ai.py`

```python
def ask_gemini(content, response_format=None):
    body = {"model": settings.GEMINI_MODEL, "input": content, "store": False}
    if response_format:
        body["response_format"] = response_format
    headers = {"x-goog-api-key": settings.GEMINI_API_KEY}
    response = requests.post(API_URL, headers=headers, json=body, timeout=90)
    response.raise_for_status()
    return read_answer(response.json())
```

- The key goes in a header, not in the address.
- `response_format` asks for JSON.
- `store: False` asks Google not to keep the chat for later use.

## Expected output

- Without a key: notes with a Demo mode badge
- Without a key: audio gets a sample text, with a clear warning
- With a key: a real transcript and a Written by Gemini AI badge

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Demo mode is still showing with a key | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| `404` from Gemini | The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`. |
| The key was uploaded to GitHub | Delete that key in Google AI Studio immediately and make a new one. |

## Quick quiz

1. Why do we check the AI's JSON?

   <details><summary>Answer</summary>AI can return wrong or missing parts, and the page must not crash.</details>

2. What happens to audio when there is no key?

   <details><summary>Answer</summary>It is not read. The app shows a sample text and says so.</details>

3. Why is the audio limit 14 MB?

   <details><summary>Answer</summary>Base64 makes it one third bigger, and one request can have at most 20 MB.</details>

---

Next: [Part 15](../part-15/README.md)
