# Part 13: Main logic: fix mistakes and change the tone

**Project:** AI Grammar and Tone Rewriter | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Fix common mistakes with rules, change the tone with word lists and show every change in colour.

After this part you can:

- Replace text with regex and remember each change
- Use dictionaries as word lists
- Compare two texts with difflib

## The idea in simple words

Your English teacher corrects an essay with a red pen. You see the wrong word and the right word together. That is how you learn, and our app does the same.

- **Rule:** A pattern and its correction, such as two equal words in a row.
- **Dictionary:** Pairs such as `utilize: use`. Python finds the new word quickly.
- **difflib:** A part of Python that finds what is different between two texts.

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

1. Write `services/grammar.py` with one rule after another.
2. Write `services/tone.py` with three word lists.
3. Write `services/diff.py`.
4. Create `RewriteForm`, the view and the URL.
5. Create `rewrite.html` and `_result.html`.
6. Test with `Leave request to a teacher`.

## Files in this part

| File | Status |
|---|---|
| `writer/forms.py` | changed |
| `writer/services/diff.py` | new |
| `writer/services/grammar.py` | new |
| `writer/services/tone.py` | new |
| `writer/static/writer/style.css` | changed |
| `writer/templates/writer/_result.html` | new |
| `writer/templates/writer/base.html` | changed |
| `writer/templates/writer/draft_detail.html` | changed |
| `writer/templates/writer/rewrite.html` | new |
| `writer/urls.py` | changed |
| `writer/views.py` | changed |

## Code explained

### Replace and remember

`writer/services/grammar.py`

```python
def replace(text, pattern, new, name, changes, flags=re.IGNORECASE):
    """Works like re.sub, but also remembers every change."""
    def change(match):
        after = new(match) if callable(new) else match.expand(new)
        changes.append({"name": name, "before": match[0], "after": after})
        return after

    return re.sub(pattern, change, text, flags=flags)
```

- `change` runs once for every match.
- Each change is saved with its name, the old text and the new text.

### Change the tone

`writer/services/tone.py`

```python
def change_tone(text, tone):
    """Returns (new text, list of changes)."""
    changes = []
    text = replace_words(text, TONE_WORDS[tone], f"{tone.title()} word", changes)
    # A new word at the start of a sentence may need a capital letter again.
    text = re.sub(r"(?:^|[.!?]\s+)[a-z]", lambda m: m[0][:-1] + m[0][-1].upper(), text)
    return text, changes
```

- The word list depends on the tone.
- New words at the start of a sentence get a capital letter.

### Find the differences

`writer/services/diff.py`

```python
a = re.findall(r"\S+\s*", before)
b = re.findall(r"\S+\s*", after)
pieces = []
for action, a1, a2, b1, b2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if action == "equal":
        pieces.append({"kind": "same", "text": "".join(b[b1:b2])})
        continue
    if a1 < a2:
        pieces.append({"kind": "old", "text": "".join(a[a1:a2])})
    if b1 < b2:
        pieces.append({"kind": "new", "text": "".join(b[b1:b2])})
return pieces
```

- Both texts are cut into words.
- Equal parts stay plain. Changed parts become old and new.

## Expected output

- `the the` becomes `the` and `i` becomes `I`
- Old words are red and new words are green
- The list shows the rule for every change

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `i` changes inside other words | Use `\b` on both sides, so only the full word matches. |
| `had had` loses one word | Some double words are correct. Skip `had` and `that`. |
| A long phrase is not found | Check long phrases before short words. |

## Quick quiz

1. What does \b mean in a pattern?

   <details><summary>Answer</summary>The start or end of a word.</details>

2. Why are long phrases checked first?

   <details><summary>Answer</summary>So a short word does not break a longer phrase.</details>

3. Can rules fix every grammar mistake?

   <details><summary>Answer</summary>No. They only know the patterns we wrote.</details>

---

Next: [Part 14](../part-14/README.md)
