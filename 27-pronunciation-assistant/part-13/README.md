# Part 13: Main logic: compare the words

**Project:** AI Language Pronunciation Assistant | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Compare the phrase with the heard text, mark every word and calculate a score.

After this part you can:

- Clean text in many languages
- Compare two lists with difflib
- Give a fair score with simple maths

## The idea in simple words

Put two rows of beads side by side. Where the colours are the same, tick them. If a bead is missing or has a different colour, mark it. Our program does this with words.

- **difflib:** A Python library that finds how two lists or words are different.
- **Normalize:** Change text to one form, so Hello, and hello are the same word.
- **Likeness:** A number from 0 to 1. From 0.6 we call the word close.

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

Open http://127.0.0.1:8000/phrases/1/practice/ in your browser.

## Build it yourself, step by step

1. Write `split_words` and test it with Hindi.
2. Write `compare_pair` and `compare`.
3. Use `compare` in the practice view.
4. Create `_result.html`.
5. Add colours for the four kinds of words.
6. Type `Good morning how you` for phrase 1 and check the result.

## Files in this part

| File | Status |
|---|---|
| `speaking/services/__init__.py` | new |
| `speaking/services/compare.py` | new |
| `speaking/static/speaking/style.css` | changed |
| `speaking/templates/speaking/_result.html` | new |
| `speaking/templates/speaking/practice.html` | changed |
| `speaking/views.py` | changed |

## Code explained

### Walk through both lists

`speaking/services/compare.py`

```python
for _, a, b, c, d in SequenceMatcher(None, target, spoken, autojunk=False).get_opcodes():
    for word, heard in zip_longest(target[a:b], spoken[c:d], fillvalue=""):
        words.append(compare_pair(word, heard))
```

- `get_opcodes` finds equal and different parts.
- `zip_longest` pairs the words, and fills empty places with `""`.

### Name each word

`speaking/services/compare.py`

```python
def compare_pair(word, heard):
    if not word:
        return {"word": heard, "heard": heard, "status": "extra"}
    if not heard:
        return {"word": word, "heard": "", "status": "missed"}
    if word == heard:
        return {"word": word, "heard": heard, "status": "correct"}
    likeness = SequenceMatcher(None, word, heard).ratio()
    status = "close" if likeness >= CLOSE else "missed"
    return {"word": word, "heard": heard, "status": status}
```

- A word is correct, close, missed or extra.
- `ratio()` compares the letters: `week` and `weak` are close.

### Calculate the score

`speaking/services/compare.py`

```python
correct = sum(item["status"] == "correct" for item in words)
close = sum(item["status"] == "close" for item in words)
longest = max(len(target), len(spoken), 1)  # extra words make the score lower
return {
    "score": round(100 * (correct + close / 2) / longest),
```

- A correct word gives 1 point and a close word gives half.
- Extra words make the list longer, so the score goes down.

## Expected output

- `Good morning how you` gives 80% for phrase 1
- The word `are` is marked as missed
- Each word also has a text label, not only a colour

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Hindi words are cut into pieces | Keep the letters and also the marks (`M`), because vowel signs are marks. |
| `how` and `how?` are different | Remove punctuation from both texts. |
| Saying many extra words still gives 100% | Divide by the longer list. |

## Quick quiz

1. A phrase has 5 words. You say 4 correctly and miss 1. What is the score?

   <details><summary>Answer</summary>80%</details>

2. Does this score measure your accent?

   <details><summary>Answer</summary>No. It only compares the words that the browser understood.</details>

3. Why do we show a label and a colour?

   <details><summary>Answer</summary>Some people cannot see the difference between red and green.</details>

---

Next: [Part 14](../part-14/README.md)
