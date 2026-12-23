# Part 13: Main logic: patterns and safety

**Project:** Mental Wellness Journal | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Find words that appear on better and harder days, and show help contacts when an entry sounds very heavy.

After this part you can:

- Group moods by word
- Compare two weeks with averages
- Write a careful safety check

## The idea in simple words

Imagine a notebook where you mark every rainy day and what you wore. After some weeks you see what often goes together. The notebook cannot tell you why it rains.

- **defaultdict:** A dictionary that makes an empty list for each new word.
- **Average:** All numbers added together, divided by how many there are.
- **Safety check:** A rule that puts help first. It runs before everything else.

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

Open http://127.0.0.1:8000/patterns/ in your browser.

## Build it yourself, step by step

1. Write `services/safety.py` and the help box first.
2. Show the help box at the top of the entry page.
3. Write `services/patterns.py`.
4. Create the patterns page.
5. Suggest up to 3 activities that fit the mood.
6. Test with at least 3 invented entries.

## Files in this part

| File | Status |
|---|---|
| `journal/services/patterns.py` | new |
| `journal/services/safety.py` | new |
| `journal/static/journal/style.css` | changed |
| `journal/templates/journal/_help_box.html` | new |
| `journal/templates/journal/_words.html` | new |
| `journal/templates/journal/base.html` | changed |
| `journal/templates/journal/entry_detail.html` | changed |
| `journal/templates/journal/patterns.html` | new |
| `journal/urls.py` | changed |
| `journal/views.py` | changed |

## Code explained

### Help comes first

`journal/services/safety.py`

```python
def needs_help(text):
    words = f" {clean(text)} "
    return any(f" {phrase} " in words for phrase in CRISIS_PHRASES)
```

- Spaces on both sides mean whole phrases only.
- A match shows help contacts. It is not a diagnosis.
- The list can miss things, so help is on every page.

### Collect moods for each word

`journal/services/patterns.py`

```python
def word_moods(entries):
    """For every word: the moods of the entries where it appears."""
    moods = defaultdict(list)
    for entry in entries:
        if needs_help(entry.text):
            continue  # very hard days are left out of the word lists
        words = set(re.findall(r"[a-z]{3,}", entry.text.lower())) - SMALL_WORDS
        for word in words:
            moods[word].append(entry.mood)
    return moods
```

- `set` counts a word once for each entry.
- Very hard days are left out of the word lists.

### Better and harder days

`journal/services/patterns.py`

```python
found = [
    {"word": word, "times": len(moods), "average": average(moods)}
    for word, moods in word_moods(entries).items() if len(moods) >= 2
]
found.sort(key=lambda f: (f["average"], f["word"]))
better = [f for f in reversed(found) if f["average"] > usual]
harder = [f for f in found if f["average"] < usual]
return better[:limit], harder[:limit]
```

- Only words from 2 or more entries are used.
- We compare each word with your usual mood.

## Expected output

- Repeated words appear with an average mood
- An entry with crisis words shows Tele-MANAS 14416 and 112 at the top
- Such an entry shows no activities, only help

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Patterns are empty | Write 3 or more entries and use some words twice. |
| `don't` is not found | Remove apostrophes from the text before you compare. |
| The page says a word makes you sad | Wrong idea. We only show what appears together, never the reason. |

## Quick quiz

1. Does the app diagnose an illness?

   <details><summary>Answer</summary>No. Only a doctor or counsellor can do that.</details>

2. Why are help contacts on every page?

   <details><summary>Answer</summary>The word list can miss things, so help must always be visible.</details>

3. The word exam has a low average. Does the exam cause the low mood?

   <details><summary>Answer</summary>We cannot know. They only appear together.</details>

---

Next: [Part 14](../part-14/README.md)
