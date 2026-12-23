# Part 13: Main logic: summary, notes and quiz

**Project:** Voice Lecture-to-Notes Converter | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Find the important sentences of a lecture with plain Python and turn them into notes and a quiz.

After this part you can:

- Count important words with Counter
- Choose the best sentences for a summary
- Make a fill-in quiz from the text

## The idea in simple words

When a teacher repeats a word many times, students underline it. Our program does the same. It finds repeated words and keeps the sentences that contain them.

- **Common words:** Words such as the, is and we. They appear everywhere, so we ignore them.
- **Word frequency:** How many times a word appears in the lecture.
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

Open http://127.0.0.1:8000/lectures/ in your browser.

## Build it yourself, step by step

1. Write `split_sentences` and `key_words`.
2. Write `best_sentences` and test it in the shell.
3. Write `make_sections` and `make_questions`.
4. Add the `lecture_notes` view and URL.
5. Create `lecture_notes.html` and `_notes.html`.
6. Test with the lecture Photosynthesis in plants.

## Files in this part

| File | Status |
|---|---|
| `lectures/services/notes.py` | new |
| `lectures/templates/lectures/_notes.html` | new |
| `lectures/templates/lectures/lecture_detail.html` | changed |
| `lectures/templates/lectures/lecture_notes.html` | new |
| `lectures/urls.py` | changed |
| `lectures/views.py` | changed |

## Code explained

### Choose the best sentences

`lectures/services/notes.py`

```python
def best_sentences(sentences, counts, how_many):
    """Chooses the sentences whose words are used most often in the whole lecture."""
    def score(sentence):
        words = key_words(sentence)
        # Very short sentences say little, so they get no points.
        return sum(counts[word] for word in words) / len(words) if len(words) > 2 else 0

    best = sorted(sentences, key=score, reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order
```

- A sentence scores high when its words are used often.
- We divide by the number of words, so long sentences do not always win.
- The result keeps the original order.

### Hide one word

`lectures/services/notes.py`

```python
answer = inside[0]
# A wrong choice must not be in the sentence or look like the answer.
wrong = [w for w in words if w not in key_words(sentence) and w[:4] != answer[:4]]
if len(wrong) < 3:
    continue
used.add(answer)
text = re.sub(rf"\b{answer}\b", "_____", sentence, flags=re.IGNORECASE)
options = chooser.sample(wrong, 3) + [answer]
chooser.shuffle(options)
questions.append({"text": text, "options": options, "answer": answer})
```

- The answer is the most frequent word of the sentence.
- `w[:4]` stops plant and plants from both being choices.

### Put it together

`lectures/services/notes.py`

```python
def make_notes(text):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    return {
        "summary": best_sentences(sentences, counts, 4),
        "sections": make_sections(sentences, counts),
        "questions": make_questions(sentences, counts),
    }
```

- One dictionary holds the summary, notes and quiz.
- Later the AI must return the same shape.

## Expected output

- The summary has 4 sentences from the lecture
- Notes are shown in groups with headings
- The quiz has 5 questions with four choices each

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The top words are `the` and `is` | Remove the common words before counting. |
| `division by zero` | Handle a sentence that has no important words. |
| The quiz changes on every refresh | Use `random.Random(0)`, so the choices stay the same. |

## Quick quiz

1. Why do we ignore common words?

   <details><summary>Answer</summary>They appear in every text, so they do not show the topic.</details>

2. What is an extractive summary?

   <details><summary>Answer</summary>A summary made by choosing sentences from the text.</details>

3. Can this method write a new sentence?

   <details><summary>Answer</summary>No. It only selects sentences that already exist.</details>

---

Next: [Part 14](../part-14/README.md)
