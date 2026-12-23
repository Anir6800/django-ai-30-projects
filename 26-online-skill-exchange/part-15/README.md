# Part 15: Save requests and open a chat

**Project:** Online Skill Exchange | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every request, let the other student accept it, and open a private chat for the two.

After this part you can:

- Save a status with choices
- Connect messages to one request
- Allow only the two students to read a chat

## The idea in simple words

A request is like knocking on a door. The other person can open it or say no. Only after the door is open can you both sit and talk, and both can leave at any time.

- **Status:** A small word that shows the present step: waiting, accepted, declined or closed.
- **One to many:** One request has many messages. Each message belongs to one request.
- **Service function:** One function with the rules, used by pages and later by the API.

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

1. Create the `ExchangeRequest` and `Message` models and migrate.
2. Write `services/requests.py`.
3. Add a send button to the request page.
4. Write the list, chat and status views.
5. Design the chat bubbles in CSS.
6. Test with two accounts in two browsers.

## Files in this part

| File | Status |
|---|---|
| `exchange/admin.py` | changed |
| `exchange/forms.py` | changed |
| `exchange/migrations/0004_request_message.py` | new |
| `exchange/models.py` | changed |
| `exchange/services/requests.py` | new |
| `exchange/static/exchange/style.css` | changed |
| `exchange/templates/exchange/_status.html` | new |
| `exchange/templates/exchange/base.html` | changed |
| `exchange/templates/exchange/request_detail.html` | new |
| `exchange/templates/exchange/request_form.html` | changed |
| `exchange/templates/exchange/request_list.html` | new |
| `exchange/urls.py` | changed |
| `exchange/views.py` | changed |

## Code explained

### Only my requests

`exchange/services/requests.py`

```python
def requests_of(user):
    mine = Q(sender__user=user) | Q(receiver__user=user)
    return ExchangeRequest.objects.filter(mine).select_related("sender", "receiver")
```

- I can be the sender or the receiver.
- Every page and the API start from this function.

### Clear rules for every step

`exchange/services/requests.py`

```python
if exchange.status == "pending" and exchange.receiver.user == user:
    new = {"accept": "accepted", "decline": "declined"}.get(action)
elif exchange.status == "accepted" and action == "close":
    new = "closed"
else:
    new = None
if new is None:
    raise RequestError("This action is not possible now.")
```

- Only the receiver can accept or decline.
- Both sides can close a chat at any time.

### Read and write messages

`exchange/views.py`

```python
def request_detail(request, pk):
    exchange = get_object_or_404(requests_of(request.user), pk=pk)
    form = MessageForm(request.POST or None)
    if request.method == "POST" and exchange.status == "accepted" and form.is_valid():
        message = form.save(commit=False)
        message.exchange = exchange
        message.author = request.user.profile
        message.save()
        return redirect("request_detail", pk=exchange.pk)
    context = {"exchange": exchange, "form": form,
```

- Other users get a 404.
- New messages are saved only when the request is accepted.

## Expected output

- A sent request appears in both accounts
- The chat opens only after Accept
- A third account gets Page not found

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Sample students never answer | They are only sample data. Make a second account to test the chat. |
| Another user can read the chat | Start from `requests_of(request.user)`, not from all requests. |
| New messages appear only after a refresh | This is normal today. Tomorrow we add live updates. |

## Quick quiz

1. Who can accept a request?

   <details><summary>Answer</summary>Only the student who received it.</details>

2. Why can both sides close the chat?

   <details><summary>Answer</summary>Everyone must be able to stop contact at any time.</details>

3. Why are chats not shown in the admin?

   <details><summary>Answer</summary>They are private messages between two students.</details>

---

Next: [Part 16](../part-16/README.md)
