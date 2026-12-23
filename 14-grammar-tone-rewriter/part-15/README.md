# Part 15: Save rewrites and show history

**Project:** AI Grammar and Tone Rewriter | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every rewrite so students can open old versions, copy the text and see their mistakes again.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Add a Copy button with JavaScript

## The idea in simple words

Keep your corrected exam papers in a file. Before the next exam, you open the file and see the mistakes you made again and again.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Property:** A value that is calculated when we need it and not saved in the table.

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

Open http://127.0.0.1:8000/rewrite/ in your browser.

## Build it yourself, step by step

1. Create the `Rewrite` model and migrate.
2. Write `services/rewriter.py`.
3. Make the `rewrite_draft` view save and redirect.
4. Add list, detail and delete pages.
5. Add the Copy button and a History link.

## Files in this part

| File | Status |
|---|---|
| `writer/admin.py` | changed |
| `writer/migrations/0004_rewrite.py` | new |
| `writer/models.py` | changed |
| `writer/services/rewriter.py` | new |
| `writer/static/writer/copy.js` | new |
| `writer/templates/writer/_result.html` | changed |
| `writer/templates/writer/base.html` | changed |
| `writer/templates/writer/rewrite.html` | changed |
| `writer/templates/writer/rewrite_detail.html` | new |
| `writer/templates/writer/rewrite_list.html` | new |
| `writer/urls.py` | changed |
| `writer/views.py` | changed |

## Code explained

### One function for the full job

`writer/services/rewriter.py`

```python
def run_rewrite(user, draft):
    fixed, changes = fix_grammar(draft.text)
    demo_text, tone_changes = change_tone(fixed, draft.tone)
    text, source = rewrite_text(draft.text, draft.tone, demo_text)
    return Rewrite.objects.create(
        owner=user, draft=draft, tone=draft.tone, original=draft.text,
        text=text, source=source, changes=changes + tone_changes,
    )
```

- Fix, change the tone, ask Gemini or demo, save.
- The list of changes is saved as JSON.

### A very short view

`writer/views.py`

```python
def rewrite_draft(request):
    form = RewriteForm(request.POST or None, user=request.user, initial=request.GET)
    if request.method == "POST" and form.is_valid():
        rewrite = run_rewrite(request.user, form.cleaned_data["draft"])
        return redirect("rewrite_detail", pk=rewrite.pk)
    return render(request, "writer/rewrite.html", {"form": form})
```

- All the work is in the service.
- Redirect to the saved result.

### The Copy button

`writer/static/writer/copy.js`

```text
button.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(document.getElementById("new-text").textContent);
    button.textContent = "Copied";
  } catch {
    button.textContent = "Select the text and press Ctrl+C";
  }
});
```

- `clipboard` puts the text in the copy memory of the computer.
- If the browser says no, the button tells the user what to do.

## Expected output

- After a rewrite you go to a saved result page
- History lists every rewrite with its tone
- Copy text puts the new text on the clipboard

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: writer_rewrite` | Run `makemigrations` and `migrate`. |
| Results of all users are visible | Use `request.user.rewrites`, not `Rewrite.objects.all()`. |
| Copy does not work | Browsers allow it only on `localhost`, `127.0.0.1` or HTTPS pages. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we save a copy of the original text?

   <details><summary>Answer</summary>The draft can change later, but the result must show the old words.</details>

3. Why use select_related in the history?

   <details><summary>Answer</summary>To avoid a separate query for each row.</details>

---

Next: [Part 16](../part-16/README.md)
