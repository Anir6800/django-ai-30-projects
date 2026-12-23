# Part 13: Main logic: signs in the language

**Project:** AI News Summary and Bias Detector | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Mark emotional, absolute and one-sided words with a reason, and make a short summary.

After this part you can:

- Search many words with one pattern
- Show marked text safely
- Measure signs fairly with a rate

## The idea in simple words

A cricket commentator can shout about an unbelievable shot, or simply say four runs. Both describe the same ball. Our app marks the words that add feeling, so you can see the plain event behind them.

- **Bias:** Showing one side more than the other. Word choice can be a sign of it.
- **Regular expression:** A search pattern. Ours looks for whole words only.
- **Rate:** Signs in every 100 words, so short and long stories can be compared.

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

Open http://127.0.0.1:8000/articles/ in your browser.

## Build it yourself, step by step

1. Write the word lists and reasons in `services/signs.py`.
2. Write `split_signs`, `signs_per_100_words` and `level`.
3. Write `make_summary` in `services/summary.py`.
4. Add the `article_check` view and URL.
5. Create `article_check.html` and `_report.html`.
6. Compare the two sample stories about the bus lane.

## Files in this part

| File | Status |
|---|---|
| `news/services/signs.py` | new |
| `news/services/summary.py` | new |
| `news/static/news/style.css` | changed |
| `news/templates/news/_report.html` | new |
| `news/templates/news/article_check.html` | new |
| `news/templates/news/article_detail.html` | changed |
| `news/urls.py` | changed |
| `news/views.py` | changed |

## Code explained

### Cut the text into pieces

`news/services/signs.py`

```python
def split_signs(text):
    """Cuts the text into pieces. A piece with a sign also has a kind."""
    pieces = []
    for part in PATTERN.split(text):
        if part:
            pieces.append({"text": part, "kind": KIND_OF.get(part.lower(), "")})
    return pieces
```

- `PATTERN.split` keeps the found words in the list.
- Pieces are printed one by one, so user text is always escaped.

### Compare fairly

`news/services/signs.py`

```python
def signs_per_100_words(sign_count, text):
    words = len(text.split())
    return round(100 * sign_count / words, 1) if words else 0


def level(rate):
    if rate < 1:
        return "Few signs"
    return "Some signs" if rate < 4 else "Many signs"
```

- 10 signs in a long story are less than 10 in a short one.
- The limits 1 and 4 are our own choice, not a scientific rule.

### Prefer calm sentences

`news/services/summary.py`

```python
def sentence_score(sentence, counts):
    words = key_words(sentence)
    if len(words) < 3:
        return 0  # very short sentences say little
    score = sum(counts[word] for word in words) / len(words)
    # Every sign makes the score smaller, so calm sentences often win.
    return score / (1 + 3 * len(find_signs(sentence)))
```

- Often used words show the topic.
- A sentence with signs gets a smaller score.

## Expected output

- The calm bus story has no marked words
- The Shocking story has many marked words and a reason for each
- Every report says: This shows language signs, not truth

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `never` is marked inside `neverending` | Use `\b` on both sides, so only whole words match. |
| `everyone` is found but not `everyone knows` | Put longer phrases first in the pattern. |
| HTML from a story runs in the page | Never use `|safe` for user text. Print each piece normally. |

## Quick quiz

1. Does a marked word prove that a story is false?

   <details><summary>Answer</summary>No. It only shows how the story is written.</details>

2. Why do we use signs in every 100 words?

   <details><summary>Answer</summary>A long story naturally has more words, so a rate is fairer.</details>

3. Why do we show a reason?

   <details><summary>Answer</summary>The reader can agree or disagree. A number alone explains nothing.</details>

---

Next: [Part 14](../part-14/README.md)
