# Part 15: Requests: phone only after a yes

**Project:** Blood Donor Finder | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Send a request to a donor, let the donor answer, and show the phone number only after a yes.

After this part you can:

- Save a request with a status
- Protect data with one property
- Show sent and received requests

## The idea in simple words

A good friend does not give your number to a stranger. The friend asks you first, and shares it only when you say yes.

- **Status field:** One word that says where the request is: pending, accepted or declined.
- **UniqueConstraint:** A database rule. Here, one need can ask the same donor only once.
- **require_POST:** The view answers only a form button, never a plain link.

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

1. Create the `ContactRequest` model and migrate.
2. Write `services/contact.py`.
3. Add an Ask button beside every match.
4. Write the views for asking and answering.
5. Create the Requests page and add it to the menu.
6. Test with two accounts in two different browsers.

## Files in this part

| File | Status |
|---|---|
| `donors/admin.py` | changed |
| `donors/migrations/0004_contact_request.py` | new |
| `donors/models.py` | changed |
| `donors/services/contact.py` | new |
| `donors/templates/donors/_matches.html` | changed |
| `donors/templates/donors/base.html` | changed |
| `donors/templates/donors/need_detail.html` | changed |
| `donors/templates/donors/request_list.html` | new |
| `donors/urls.py` | changed |
| `donors/views.py` | changed |

## Code explained

### One place for the privacy rule

`donors/models.py`

```python
def phone(self):
    """The number is visible only after the donor says yes."""
    return self.donor.phone if self.status == self.Status.ACCEPTED else ""
```

- Every page and the API use this property.
- Without a yes it returns an empty text.

### Ask a donor

`donors/services/contact.py`

```python
def ask_donor(need, donor):
    """Returns the request. Asking twice does not create a second one."""
    status = ContactRequest.Status.PENDING
    if donor.owner is None:
        # Sample donors have no account, so they say yes at once for practice.
        status = ContactRequest.Status.ACCEPTED
    request, _ = ContactRequest.objects.get_or_create(need=need, donor=donor, defaults={
        "message": need.message or demo_message(need), "status": status,
    })
    return request
```

- Sample donors have no account, so they accept at once.
- A real donor must answer first.
- `get_or_create` avoids double requests.

### The donor's answer

`donors/views.py`

```python
def request_answer(request, pk):
    waiting = ContactRequest.objects.filter(status="pending", donor__owner=request.user)
    item = get_object_or_404(waiting, pk=pk)
    accepted = request.POST.get("answer") == "yes"
    item.status = "accepted" if accepted else "declined"
    item.save()
    messages.success(request, "Your answer was saved.")
    return redirect("request_list")
```

- Only the owner of the donor profile can answer.
- An answer can be given only once.

## Expected output

- Asking a sample donor shows a fake phone number at once
- A real donor sees the request and can say yes or no
- The phone stays hidden while the answer is pending

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `405 Method Not Allowed` | Use a form with `method="post"`, not a link. |
| `UNIQUE constraint failed` | Use `get_or_create`, so one donor is asked only once. |
| The phone is in the page's HTML | Hiding it with CSS is not enough. Do not send it to the page at all. |

## Quick quiz

1. When is the phone number visible?

   <details><summary>Answer</summary>Only after the donor accepts the request.</details>

2. Why is the rule written in one property?

   <details><summary>Answer</summary>One place for the rule means no page can forget it.</details>

3. Why do sample donors accept at once?

   <details><summary>Answer</summary>They have no account, and students can see the full flow.</details>

---

Next: [Part 16](../part-16/README.md)
