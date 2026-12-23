# Part 13: Main logic: summary and keywords

**Project:** Smart Document Summarizer | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Find the important sentences of a document with plain Python and show keywords and questions.

After this part you can:

- Count important words with Counter
- Choose the best sentences for a summary
- Offer short, medium and long results

## The idea in simple words

When a report repeats a word many times, that word is the topic. Our program finds the repeated words first. Then it keeps the sentences that contain them, like a reader with a yellow marker.

- **Common words:** Words such as the, is and we. They appear everywhere, so we ignore them.
- **Word frequency:** How many times a word appears in the document.
- **Extractive summary:** A summary made from sentences of the original text. Nothing new is written.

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

Open http://127.0.0.1:8000/documents/ in your browser.

## Build it yourself, step by step

1. Write `split_sentences` and `key_words`.
2. Write `best_sentences` and test it in the shell.
3. Write `find_keywords` and `make_questions`.
4. Add the `document_summary` view and URL.
5. Add the length form to the detail page.
6. Create `document_summary.html` and `_summary.html`.

## Files in this part

| File | Status |
|---|---|
| `docs/services/summary.py` | new |
| `docs/static/docs/style.css` | changed |
| `docs/templates/docs/_summary.html` | new |
| `docs/templates/docs/document_detail.html` | changed |
| `docs/templates/docs/document_summary.html` | new |
| `docs/urls.py` | changed |
| `docs/views.py` | changed |

## Code explained

### Give each sentence points

`docs/services/summary.py`

```python
def sentence_score(sentence, counts):
    words = key_words(sentence)
    # Very short sentences say little, so they get no points.
    return sum(counts[word] for word in words) / len(words) if len(words) > 3 else 0
```

- Often used words give more points.
- We divide by the number of words, so long sentences do not always win.

### Choose the best sentences

`docs/services/summary.py`

```python
def best_sentences(sentences, counts, how_many):
    def score(sentence):
        return sentence_score(sentence, counts)

    best = sorted(sentences, key=score, reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order
```

- `sorted` puts the highest points first.
- The last line brings back the original order.

### Put it together

`docs/services/summary.py`

```python
def make_summary(text, length="medium"):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    keywords = find_keywords(counts)
    return {
        "points": best_sentences(sentences, counts, LENGTHS[length]),
        "keywords": keywords,
        "questions": make_questions(sentences, counts, keywords),
    }
```

- `LENGTHS` turns short, medium or long into a number.
- Later the AI must return the same three names.

## Expected output

- A medium summary has 5 sentences from the document
- The page shows how much shorter the text is
- Each question opens a sentence from the document

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The top keywords are `the` and `is` | Remove the common words before counting. |
| `division by zero` | Handle a sentence that has no important words. |
| `KeyError: 'xyz'` from the address | Check that the length is one of the names in `LENGTHS`. |

## Quick quiz

1. Why do we ignore common words?

   <details><summary>Answer</summary>They appear in every text, so they do not show the topic.</details>

2. What is an extractive summary?

   <details><summary>Answer</summary>A summary made by choosing sentences from the text.</details>

3. Can this method explain an idea in new words?

   <details><summary>Answer</summary>No. It only selects sentences that already exist.</details>

---

Next: [Part 14](../part-14/README.md)
