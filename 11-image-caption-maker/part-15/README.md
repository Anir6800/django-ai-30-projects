# Part 15: Save suggestions and use a caption

**Project:** Image Caption and Hashtag Maker | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every set of suggestions, and let the user choose one caption and copy it.

After this part you can:

- Save lists with JSONField
- Move shared logic to a service
- Copy text with a little JavaScript

## The idea in simple words

A photographer shows you three prints. You choose one for the frame, but he keeps the other two in your file, so you can change your mind later.

- **JSONField:** One column that can keep a Python list or dictionary.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Clipboard:** The place where copied text waits until you paste it.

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

Open http://127.0.0.1:8000/posts/ in your browser.

## Build it yourself, step by step

1. Create the `Suggestion` model and migrate.
2. Write `services/suggestions.py`.
3. Make the `post_suggest` view save and redirect.
4. Add list, detail, use and delete views.
5. Add the Use this caption buttons.
6. Write `copy.js` for the Copy text button.

## Files in this part

| File | Status |
|---|---|
| `captions/admin.py` | changed |
| `captions/migrations/0004_suggestion.py` | new |
| `captions/models.py` | changed |
| `captions/services/suggestions.py` | new |
| `captions/static/captions/copy.js` | new |
| `captions/templates/captions/base.html` | changed |
| `captions/templates/captions/post_detail.html` | changed |
| `captions/templates/captions/suggestion.html` | changed |
| `captions/templates/captions/suggestion_list.html` | new |
| `captions/urls.py` | changed |
| `captions/views.py` | changed |

## Code explained

### One function for the full job

`captions/services/suggestions.py`

```python
def make_suggestion(post):
    with post.photo.open("rb") as file:
        facts = read_photo(open_photo(file))
    captions, hashtags, source = suggest(post, facts)
    return Suggestion.objects.create(
        post=post, mood=post.mood, facts=facts,
        captions=captions, hashtags=hashtags, source=source,
    )
```

- Read the photo, get captions, save.
- The mood is saved too, because the post can change later.

### Copy the choice into the post

`captions/services/suggestions.py`

```python
def use_caption(suggestion, number):
    """Copies caption 0, 1 or 2 and the hashtags into the post."""
    post = suggestion.post
    post.caption = suggestion.captions[number]
    post.hashtags = " ".join(suggestion.hashtags)
    post.save(update_fields=["caption", "hashtags"])
    return post
```

- `number` is 0, 1 or 2.
- `update_fields` saves only the two changed columns.

### The copy button

`captions/static/captions/copy.js`

```text
if (copyButton) {
  copyButton.addEventListener("click", async () => {
    const text = document.getElementById("post-text").innerText;
    try {
      await navigator.clipboard.writeText(text);
      copyButton.textContent = "Copied";
    } catch (error) {
      copyButton.textContent = "Please select and copy the text yourself";
    }
  });
}
```

- `writeText` puts the text on the clipboard.
- If the browser does not allow it, the button tells the user.

## Expected output

- After Suggest captions you go to a saved page
- Use this caption fills the post, and you can still edit it
- History lists every set of suggestions

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: captions_suggestion` | Run `makemigrations` and `migrate`. |
| Copy does not work on another computer | Browsers allow copying only on `https` or on your own computer. |
| Results of all users are visible | Filter with `post__owner=request.user`. |

## Quick quiz

1. What can a JSONField store?

   <details><summary>Answer</summary>Lists, dictionaries, numbers and text.</details>

2. Why do we check the caption number in the view?

   <details><summary>Answer</summary>Someone can type any number in the address.</details>

3. What happens to the suggestions when a post is deleted?

   <details><summary>Answer</summary>They are deleted too, because of CASCADE.</details>

---

Next: [Part 16](../part-16/README.md)
