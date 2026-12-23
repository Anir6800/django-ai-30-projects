# Part 16: Search, pages and live chat

**Project:** Online Skill Exchange | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Find skills quickly, split long lists into pages, and show new chat messages without a refresh.

After this part you can:

- Search and filter a list
- Split a long list into pages
- Update a chat with polling

## The idea in simple words

Polling is like a child on a long bus ride who asks every few minutes: are we there yet? The page asks the server every 4 seconds: any new messages?

- **Query string:** The part of an address after `?`, such as `?q=chess&page=2`.
- **Paginator:** Django's tool that cuts a long list into pages.
- **Polling:** The page asks the server again and again at a fixed time.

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

Open http://127.0.0.1:8000/requests/ in your browser.

## Build it yourself, step by step

1. Read `q` and `category` in `skill_list` and use `Paginator`.
2. Create `_pagination.html`.
3. Write the `new_messages` view that returns JSON.
4. Write `chat.js` and load it on the chat page.
5. Open the chat in two browsers and test it.

## Files in this part

| File | Status |
|---|---|
| `exchange/static/exchange/chat.js` | new |
| `exchange/templates/exchange/_pagination.html` | new |
| `exchange/templates/exchange/request_detail.html` | changed |
| `exchange/templates/exchange/request_list.html` | changed |
| `exchange/templates/exchange/skill_list.html` | changed |
| `exchange/urls.py` | changed |
| `exchange/views.py` | changed |

## Code explained

### Search and pages

`exchange/views.py`

```python
query = request.GET.get("q", "").strip()
category = request.GET.get("category", "")
if query:
    skills = skills.filter(Q(name__icontains=query) | Q(description__icontains=query))
if category:
    skills = skills.filter(category=category)
page = Paginator(skills, 6).get_page(request.GET.get("page"))
```

- `|` between `Q` objects means OR.
- `get_page` also handles wrong page numbers safely.

### Send only new messages

`exchange/views.py`

```python
found = exchange.messages.filter(pk__gt=after).select_related("author")
data = [
    {"id": m.pk, "author": m.author.name, "text": m.text,
     "mine": m.author.user_id == request.user.pk}
    for m in found
]
return JsonResponse({"messages": data, "status": exchange.status})
```

- `pk__gt=after` means newer than the last one.
- The answer is JSON, not a full page.

### Ask again and again

`exchange/static/exchange/chat.js`

```text
async function checkMessages() {
  const response = await fetch(`${chat.dataset.url}?after=${last}`);
  if (!response.ok) return;
  const data = await response.json();
  for (const message of data.messages) {
    if (message.id <= last) continue;
    addBubble(message);
    last = message.id;
    chat.scrollTop = chat.scrollHeight;
  }
  if (data.status !== chat.dataset.status) location.reload();
}
```

- `fetch` asks without reloading the page.
- `setInterval` repeats this every 4 seconds.

## Expected output

- Searching `basics` shows only matching skills
- `/skills/` shows 6 skills and page numbers below them
- A new chat message appears in about 4 seconds without a refresh

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| The same message appears again and again | Save the newest id in `last` after each message. |
| HTML in a message is shown as a real button | Use `textContent`, never `innerHTML`, for user text. |

## Quick quiz

1. What is polling?

   <details><summary>Answer</summary>Asking the server again and again at a fixed time.</details>

2. Why do we send ?after=ID?

   <details><summary>Answer</summary>To get only new messages and keep the answer small.</details>

3. Why use textContent and not innerHTML?

   <details><summary>Answer</summary>So a message can never run code in the reader's browser.</details>

---

Next: [Part 17](../part-17/README.md)
