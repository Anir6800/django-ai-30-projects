# Part 13: Main logic: understand the email and fill a template

**Project:** AI Email Reply Generator | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Guess the kind of email from keywords, choose a fitting template and fill in the user's points.

After this part you can:

- Score a text with keywords
- Fill placeholders safely
- Change the greeting and ending by tone

## The idea in simple words

A post office worker reads a few words on an envelope and puts it in the right box. Our app looks for a few words and takes the right template.

- **Intent:** What the writer wants, such as a meeting or an answer.
- **Placeholder:** An empty place such as `{points}` that is filled later.
- **Score:** Points for each keyword. A word in the subject gives 3 points, a word in the text gives 1.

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

1. Write `services/intent.py` with a word list for each kind of email.
2. Write `services/template_reply.py`.
3. Create `ReplyForm`, the `write_reply` view and the URL.
4. Create `write_reply.html` and `_result.html`.
5. Test with the emails in `samples/emails.txt`.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/forms.py` | changed |
| `mailhelper/services/__init__.py` | new |
| `mailhelper/services/intent.py` | new |
| `mailhelper/services/template_reply.py` | new |
| `mailhelper/templates/mailhelper/_result.html` | new |
| `mailhelper/templates/mailhelper/base.html` | changed |
| `mailhelper/templates/mailhelper/received_email_detail.html` | changed |
| `mailhelper/templates/mailhelper/write_reply.html` | new |
| `mailhelper/urls.py` | changed |
| `mailhelper/views.py` | changed |

## Code explained

### Find the best intent

`mailhelper/services/intent.py`

```python
best, best_score, best_words = "other", 0, []
for intent, words in KEYWORDS.items():
    in_subject, in_body = find_words(subject, words), find_words(body, words)
    score = SUBJECT_POINTS * len(in_subject) + len(in_body)
    if score > best_score:
        found = list(dict.fromkeys(in_subject + in_body))  # removes duplicates
        best, best_score, best_words = intent, score, found
return {"intent": best, "words": best_words}
```

- Each kind of email gets a score.
- Only a higher score wins, so no words means `other`.
- We keep the found words to show the reason.

### Fill the empty places

`mailhelper/services/template_reply.py`

```python
def fill(text, values):
    """Replaces {name}, {topic} and {points} in one pass. Other {words} stay."""
    return re.sub(r"\{(\w+)\}", lambda match: values.get(match[1], match[0]), text)
```

- `values.get` returns our text, or leaves unknown words unchanged.
- We do not use `str.format` with text from users. It can crash or show secret values.

### Length and tone

`mailhelper/services/template_reply.py`

```python
paragraphs = [part.strip() for part in re.split(r"\n\s*\n", body)]
if email.length == "short":  # keep the first paragraph and the answer
    paragraphs = [p for i, p in enumerate(paragraphs) if i == 0 or "{points}" in p]
if email.tone == "sorry":
    paragraphs.insert(1, SORRY_LINE)
```

- Short keeps the first paragraph and the answer.
- The tone sorry adds one more line.

## Expected output

- The email about a project review is found as Meeting
- Your points are in the middle of the reply
- The page shows the words that were found

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Every email is a thank you note | Many emails end with thank you. Give more points to words in the subject. |
| `show` is found as the word `how` | Use `\b` around the word, so only full words match. |
| `{points}` is still in the reply | The name in the template and in `values` must be the same. |

## Quick quiz

1. Why do words in the subject get more points?

   <details><summary>Answer</summary>The subject says what the email is about.</details>

2. What happens when no keyword is found?

   <details><summary>Answer</summary>The kind is other and the general template is used.</details>

3. Can keywords understand every email?

   <details><summary>Answer</summary>No. They only know the words in our lists, so the user must check.</details>

---

Next: [Part 14](../part-14/README.md)
