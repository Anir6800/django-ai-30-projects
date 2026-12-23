# Part 12: Paste an email and choose the reply style

**Project:** AI Email Reply Generator | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Save the email you received together with your main points, the tone and the length.

After this part you can:

- Build a second model with an owner
- Clean text that has many lines
- Make an inbox page for one user

## The idea in simple words

Tell a friend: here is the letter, here is my answer, please write it politely. The friend needs all three things. Our form collects the same information.

- **Key points:** Your real answer in a few short lines. The app adds only the polite words.
- **related_name:** Lets us write `user.received_emails` to get all emails of one user.
- **Cleaning:** Removing empty lines and extra marks before the data is saved.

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

Open http://127.0.0.1:8000/inbox/add/ in your browser.

## Build it yourself, step by step

1. Create the `ReceivedEmail` model and migrate.
2. Write `ReceivedEmailForm` with two clean methods.
3. Add the inbox, add, detail and delete views.
4. Create `inbox.html` and `received_email_detail.html`.
5. Paste the first email from `samples/emails.txt`.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/forms.py` | changed |
| `mailhelper/migrations/0003_received_email.py` | new |
| `mailhelper/models.py` | changed |
| `mailhelper/static/mailhelper/style.css` | changed |
| `mailhelper/templates/mailhelper/base.html` | changed |
| `mailhelper/templates/mailhelper/inbox.html` | new |
| `mailhelper/templates/mailhelper/received_email_detail.html` | new |
| `mailhelper/urls.py` | changed |
| `mailhelper/views.py` | changed |
| `samples/emails.txt` | new |

## Code explained

### What we need for a reply

`mailhelper/models.py`

```python
sender_name = models.CharField("who wrote to you?", max_length=60)
subject = models.CharField(max_length=150)
body = models.TextField("their email")
key_points = models.TextField("your answer, one point on each line")
tone = models.CharField(
    "tone of the reply", max_length=10, choices=TONES, default="formal")
length = models.CharField(
    "length of the reply", max_length=10, choices=LENGTHS, default="normal")
```

- The text in quotes becomes the label in the form.
- `choices` makes a dropdown for tone and length.

### Clean many lines

`mailhelper/forms.py`

```python
def clean_key_points(self):
    lines = [line.strip(" -\t") for line in self.cleaned_data["key_points"].splitlines()]
    lines = [line for line in lines if line]
    if not 1 <= len(lines) <= MAX_POINTS:
        raise forms.ValidationError(f"Please write 1 to {MAX_POINTS} points.")
    return "\n".join(lines)
```

- `splitlines` cuts the text into lines.
- Empty lines and dashes are removed.
- We accept 1 to 5 points.

### Only my emails

`mailhelper/views.py`

```python
def inbox(request):
    emails = request.user.received_emails.all()
    return render(request, "mailhelper/inbox.html", {"emails": emails})
```

- `request.user.received_emails` can never show another user's email.

## Expected output

- The form has tone and length dropdowns
- The saved email shows your points in a grey box
- The inbox shows only your own emails

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed: owner_id` | Set `email.owner = request.user` before `save()`. |
| Old emails of another user are visible | Use `request.user.received_emails`, not `ReceivedEmail.objects.all()`. |
| All points are in one line on the page | Use `white-space: pre-wrap` in the CSS. |

## Quick quiz

1. Why do we ask for key points?

   <details><summary>Answer</summary>The app cannot know your real answer. It only writes it politely.</details>

2. What does splitlines do?

   <details><summary>Answer</summary>It cuts a text into a list of lines.</details>

3. Why must we use made-up emails in a demo?

   <details><summary>Answer</summary>Real emails contain private information about other people.</details>

---

Next: [Part 13](../part-13/README.md)
