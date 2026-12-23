# Part 12: Import stories from RSS text

**Project:** AI News Summary and Bias Detector | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Read many stories at once from pasted RSS text, and handle strange or dangerous XML safely.

After this part you can:

- Read XML with Python
- Refuse dangerous input
- Create many rows without duplicates

## The idea in simple words

A newspaper bundle arrives with a rope around it. We first check that the bundle is safe. Then we open it, take out each paper, and throw away the empty pages.

- **RSS:** An XML list of new stories that many news sites publish.
- **XML:** Text with tags such as `<title>`. It looks like HTML, but with stricter rules.
- **strip_tags:** A Django tool that removes HTML tags and keeps the words.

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

Open http://127.0.0.1:8000/articles/import/ in your browser.

## Build it yourself, step by step

1. Write `services/rss.py` with `read_feed`.
2. Create `FeedForm`. Its clean method returns the stories.
3. Write the `article_import` view and URL.
4. Add Import RSS to the menu.
5. Paste `samples/sample_feed.xml` and import it.
6. We paste the text and do not download it. A server that opens any address given by a user can be misused.

## Files in this part

| File | Status |
|---|---|
| `news/forms.py` | changed |
| `news/services/__init__.py` | new |
| `news/services/rss.py` | new |
| `news/templates/news/base.html` | changed |
| `news/urls.py` | changed |
| `news/views.py` | changed |
| `samples/sample_feed.xml` | new |

## Code explained

### Refuse dangerous XML

`news/services/rss.py`

```python
if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
    raise FeedError("This feed contains a DOCTYPE, which we do not accept.")
try:
    root = ET.fromstring(text.strip())
except (ET.ParseError, ValueError, LookupError) as error:
    raise FeedError("This is not correct XML. Copy the full text of the feed.") from error
```

- ENTITY can make a tiny file fill the memory.
- Wrong XML becomes a friendly error, not a crash.

### Take each story

`news/services/rss.py`

```python
for item in root.findall("channel/item")[:MAX_ITEMS]:
    title = clean(item.findtext("title", ""))
    body = clean(item.findtext("description", ""))
    if title and len(body.split()) >= MIN_WORDS:
        stories.append({
            "title": title[:200], "source_name": source[:80], "text": body[:20000],
        })
```

- We read at most 10 items.
- Very short notices are skipped.

### Save without duplicates

`news/views.py`

```python
for story in form.cleaned_data["feed"]:
    # The same story is not added two times for the same user.
    _, is_new = Article.objects.get_or_create(
        owner=request.user, title=story["title"], source_name=story["source_name"],
        defaults={"text": story["text"], "category": category},
    )
    added += is_new
```

- `get_or_create` looks for the same title first.
- The owner is always the logged-in user.

## Expected output

- The sample feed adds 3 stories
- The short Holiday notice is skipped
- Importing the same feed again adds 0 stories

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `This is not correct XML` | Copy the page source, not the nice page that the browser shows. |
| HTML tags are visible in the story | Clean the text with `unescape` and `strip_tags`. |
| An Atom feed gives no stories | Atom uses other tag names. This lesson reads only RSS 2.0. |

## Quick quiz

1. What is RSS?

   <details><summary>Answer</summary>An XML list of the newest stories of a website.</details>

2. Why do we refuse ENTITY?

   <details><summary>Answer</summary>It can make a small text grow very big and stop the server.</details>

3. Why does our server not open any web address from a user?

   <details><summary>Answer</summary>The user could make it open private addresses inside our network.</details>

---

Next: [Part 13](../part-13/README.md)
