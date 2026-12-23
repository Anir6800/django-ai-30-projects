# Part 15: Save, change and copy replies

**Project:** AI Email Reply Generator | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every reply so users can change it, copy it into their mail app and find it again later.

After this part you can:

- Move shared logic to a service
- Let the user correct a saved result
- Add a Copy button with JavaScript

## The idea in simple words

A good secretary writes a letter, but does not post it. You read it, change a word and sign it. Our app also gives you the last decision.

- **Service function:** One function that does the full job, used by pages and later by the API.
- **JSONField:** One column that can keep a Python list, such as the found words.
- **Human check:** A person reads the text before it is used. The app never sends mail.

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

Open http://127.0.0.1:8000/reply/ in your browser.

## Build it yourself, step by step

1. Create the `Reply` model and migrate.
2. Write `services/reply_writer.py`.
3. Make the `write_reply` view save and redirect.
4. Add list, detail, edit and delete pages.
5. Add the Copy button and a History link.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/admin.py` | changed |
| `mailhelper/forms.py` | changed |
| `mailhelper/migrations/0004_reply.py` | new |
| `mailhelper/models.py` | changed |
| `mailhelper/services/reply_writer.py` | new |
| `mailhelper/static/mailhelper/copy.js` | new |
| `mailhelper/templates/mailhelper/_result.html` | changed |
| `mailhelper/templates/mailhelper/base.html` | changed |
| `mailhelper/templates/mailhelper/reply_detail.html` | new |
| `mailhelper/templates/mailhelper/reply_list.html` | new |
| `mailhelper/templates/mailhelper/write_reply.html` | changed |
| `mailhelper/urls.py` | changed |
| `mailhelper/views.py` | changed |

## Code explained

### One function for the full job

`mailhelper/services/reply_writer.py`

```python
def run_reply(user, email):
    guess = detect_intent(email.subject, email.body)
    template = choose_template(EmailTemplate.objects.visible_to(user), guess["intent"])
    body = template.body if template else BASIC_BODY
    my_name = user.first_name or user.username.title()
    subject, demo_text = template_reply(email, body, my_name)
    text, source = write_with_ai(email, my_name, demo_text)
```

- Guess the kind, choose a template, fill it.
- Gemini writes the text if there is a key.

### Change a saved reply

`mailhelper/views.py`

```python
def reply_update(request, pk):
    reply = get_object_or_404(Reply, pk=pk, owner=request.user)
    form = EditReplyForm(request.POST or None, instance=reply)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Reply updated.")
        return redirect("reply_detail", pk=reply.pk)
    context = {"form": form, "heading": "Change the reply"}
    return render(request, "mailhelper/form.html", context)
```

- Only the owner can open this page.
- The same `form.html` is used again.

### The Copy button

`mailhelper/static/mailhelper/copy.js`

```text
button.addEventListener("click", async () => {
  try {
    const reply = document.getElementById("reply-text").textContent;
    await navigator.clipboard.writeText(reply);
    button.textContent = "Copied";
  } catch {
    button.textContent = "Select the text and press Ctrl+C";
  }
});
```

- `clipboard` puts the text in the copy memory of the computer.
- If the browser says no, the button tells the user what to do.

## Expected output

- After writing you go to a saved reply page
- Change it opens a form with the reply inside
- Copy reply puts the text on the clipboard

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: mailhelper_reply` | Run `makemigrations` and `migrate`. |
| Replies of all users are visible | Use `request.user.replies`, not `Reply.objects.all()`. |
| Copy does not work | Browsers allow it only on `localhost`, `127.0.0.1` or HTTPS pages. |

## Quick quiz

1. Why does our app not send the email itself?

   <details><summary>Answer</summary>A person should read every reply first. Sending also needs a mail account and its password.</details>

2. Why do we have both ReplyForm and EditReplyForm?

   <details><summary>Answer</summary>The first chooses an email. The second changes a saved reply.</details>

3. Why use select_related in the history?

   <details><summary>Answer</summary>To avoid a separate query for each row.</details>

---

Next: [Part 16](../part-16/README.md)
