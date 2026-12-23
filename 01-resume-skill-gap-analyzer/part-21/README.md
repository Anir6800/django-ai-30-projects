# Part 21: AI chat with Gemini

**Project:** AI Resume Skill-Gap Analyzer | **Day 21 of 21** | Slides: `lesson-21.pptx` | Task: `TASK.txt`

## Goal

Add a chat button to every page, so users can ask an AI about Skill-Gap Analyzer and its topic.

After this part you can:

- Send a question from JavaScript to Django
- Give the AI clear rules and a short memory
- Protect the key, the user's data and the daily limit

## The idea in simple words

The AI is like a new helper at a shop counter. It is clever, but it knows nothing about your shop. You give it a page of rules, stand beside it, and decide how many questions it may answer.

- **System instruction:** Rules that go with every question: the topic, the length and what is not allowed.
- **Chat memory:** The AI forgets everything after each answer. We send the last few messages again.
- **Permission:** The user's saved data is sent only after the user ticks a box.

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
python manage.py test
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Create the `ChatMessage` model and migrate.
2. Write `services/chat.py` with the rules, the limit and the Gemini call.
3. Write `chat_views.py` and add four URLs.
4. Add `context.py` to the settings, so every page knows if a key is set.
5. Create `_chat.html`, `chat.css` and `chat.js`, and include them in `base.html`.
6. Create the page How we use AI.
7. Get a free key from https://aistudio.google.com/ and put it in `.env` as `GEMINI_API_KEY=`. Restart the server.
8. Privacy: on the free plan, Google may use what you send to improve its products. Never write real personal details.

## Files in this part

| File | Status |
|---|---|
| `analyzer/chat_views.py` | new |
| `analyzer/context.py` | new |
| `analyzer/migrations/0005_chat.py` | new |
| `analyzer/models.py` | changed |
| `analyzer/services/ai_features.py` | new |
| `analyzer/services/chat.py` | new |
| `analyzer/static/analyzer/chat.css` | new |
| `analyzer/static/analyzer/chat.js` | new |
| `analyzer/templates/analyzer/_chat.html` | new |
| `analyzer/templates/analyzer/ai_page.html` | new |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/tests_chat.py` | new |
| `analyzer/urls.py` | changed |
| `config/settings.py` | changed |

## Code explained

### Rules, memory, question

`analyzer/services/chat.py`

```python
def build_request(question, history=(), facts=""):
    """The rules go first, then the old messages, then the new question."""
    turns = []
    for old in history:
        turns.append(turn("user_input", old.question))
        turns.append(turn("model_output", old.answer))
    if facts:
        question = f"My saved data:\n{facts}\n\nMy question: {question}"
    turns.append(turn("user_input", question))
    return {"model": settings.GEMINI_MODEL, "store": False,
            "system_instruction": INSTRUCTIONS, "input": turns}
```

- Old messages go first, so the chat can follow the talk.
- Saved data is added only when the user agrees.

### The server is the guard

`analyzer/chat_views.py`

```python
def chat_send(request):
    if not request.user.is_authenticated:
        return problem("Please log in to chat.", 401)
    question = request.POST.get("question", "").strip()
    if not question or len(question) > 500:
        return problem("Write a question of 1 to 500 letters.", 400)
    share_data = request.POST.get("share") == "yes"
    try:
        answer = chat.ask(request.user, question, share_data)
    except chat.ChatError as error:
        return problem(str(error), 503, left=messages_left(request.user))
    return JsonResponse({"answer": answer, "left": messages_left(request.user)})
```

- Login and length are checked before Gemini is called.
- Each problem becomes a short, clear message.

### Show the answer safely

`analyzer/static/analyzer/chat.js`

```text
function addBubble(text, kind) {
  // textContent shows everything as plain text, so an answer can never run as code.
  const list = document.getElementById("chat-messages");
  const bubble = document.createElement("div");
  bubble.className = "bubble " + kind;
  bubble.textContent = text;
  list.append(bubble);
  list.scrollTop = list.scrollHeight;
  return bubble;
}
```

- `textContent` shows plain text. HTML in an answer cannot run.
- The box always scrolls to the newest message.

## Expected output

- Every page has an Ask AI button in the corner
- Without a key, the box says: Add a key to use chat
- With a key, you can ask: How is my score calculated?
- The box shows how many of your 20 messages are left today

![Part 21 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The chat still says Add a key | Save the key in `.env`, not in `.env.example`, and restart the server. |
| `403 Forbidden` when you press Send | Keep `{% csrf_token %}` inside the chat form. JavaScript sends it with FormData. |
| The AI answers questions about other topics | Make the rules in `INSTRUCTIONS` clearer and test again. An AI does not always follow rules. |

## Quick quiz

1. Why does the browser not call Gemini directly?

   <details><summary>Answer</summary>Everyone could then read our secret key in the page source.</details>

2. How does the chat remember the last question?

   <details><summary>Answer</summary>Django sends the last few messages again with every new question.</details>

3. Why is there a daily limit?

   <details><summary>Answer</summary>The free key has a limit, and one user should not use all of it.</details>

---

This is the finished project. Well done!
