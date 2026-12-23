# Part 12: A writing editor with live counts

**Project:** AI Grammar and Tone Rewriter | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let the user choose a tone and show a live count of words, sentences and characters left.

After this part you can:

- Add a choice field to an existing model
- Update a page live with JavaScript
- Count words and sentences with regex

## The idea in simple words

A taxi meter shows the fare while the car is moving. You do not wait until the end of the ride. Our counter also changes while you type.

- **Choices:** A fixed list of allowed values. The form shows them as a dropdown.
- **input event:** JavaScript runs our function after every key press.
- **Regular expression:** A pattern for searching text, such as `find every word`.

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

Open http://127.0.0.1:8000/drafts/add/ in your browser.

## Build it yourself, step by step

1. Add `TONES` and the `tone` field, then migrate.
2. Write `services/counter.py`.
3. Add the tone and the length limit to `DraftForm`.
4. Create `draft_form.html` and `counter.js`.
5. Show the count on the detail page.

## Files in this part

| File | Status |
|---|---|
| `writer/forms.py` | changed |
| `writer/management/commands/seed_demo.py` | changed |
| `writer/migrations/0003_draft_tone.py` | new |
| `writer/models.py` | changed |
| `writer/services/__init__.py` | new |
| `writer/services/counter.py` | new |
| `writer/static/writer/counter.js` | new |
| `writer/templates/writer/draft_detail.html` | changed |
| `writer/templates/writer/draft_form.html` | new |
| `writer/templates/writer/draft_list.html` | changed |
| `writer/views.py` | changed |

## Code explained

### Count in Python

`writer/services/counter.py`

```python
def count_text(text):
    words = re.findall(r"[\w'-]+", text)
    sentences = [part for part in re.split(r"[.!?]+", text) if part.strip()]
    average = round(len(words) / len(sentences)) if sentences else 0
    return {
        "words": len(words),
        "sentences": len(sentences),
        "average": average,
        "seconds": round(len(words) / WORDS_PER_MINUTE * 60),
        "long_sentences": average > 20,
    }
```

- The first pattern finds words.
- Splitting at `. ! ?` gives the sentences.
- The reading time uses 200 words for one minute.

### Count while typing

`writer/static/writer/counter.js`

```text
function showCount() {
  const words = (box.value.match(/[\w'-]+/g) || []).length;
  const sentences = box.value.split(/[.!?]+/).filter((part) => part.trim()).length;
  const left = box.maxLength - box.value.length;
  live.textContent = `${words} words | ${sentences} sentences | ${left} characters left`;
}

box.addEventListener("input", showCount);
showCount();
```

- The same idea in JavaScript.
- `textContent` shows text only, so it is safe.

### A new field

`writer/models.py`

```python
tone = models.CharField(
    "tone you want", max_length=10, choices=TONES, default="formal")
```

- `default` fills the old rows.
- Only the three tones in the list are allowed.

## Expected output

- The numbers change while you type
- The form has a tone dropdown
- The detail page shows the words and the reading time

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The count does not change | Check that `counter.js` is loaded after the form. |
| `no such column: writer_draft.tone` | Run `makemigrations` and `migrate`. |
| The dropdown shows no tone | Pass `choices=TONES` to the field. |

## Quick quiz

1. Why do we check the length again on the server?

   <details><summary>Answer</summary>A user can remove the limit in the browser.</details>

2. When does an input event happen?

   <details><summary>Answer</summary>Every time the text in the box changes.</details>

3. Why does a new field need a default?

   <details><summary>Answer</summary>Old rows need a value too.</details>

---

Next: [Part 13](../part-13/README.md)
