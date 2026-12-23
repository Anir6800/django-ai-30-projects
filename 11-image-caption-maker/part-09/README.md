# Part 09: Edit, delete and validation

**Project:** Image Caption and Hashtag Maker | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and clean the hashtags before they are saved.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Clean user input before saving

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `post updated` shown on the next page.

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

1. Add `clean_hashtags` to `PostForm`.
2. Write the `post_update` and `post_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `captions/forms.py` | changed |
| `captions/templates/captions/base.html` | changed |
| `captions/templates/captions/confirm_delete.html` | new |
| `captions/templates/captions/post_detail.html` | changed |
| `captions/urls.py` | changed |
| `captions/views.py` | changed |

## Code explained

### Tidy up what the user typed

`captions/forms.py`

```python
def tidy_hashtags(text):
    """Turns "travel, #Trip travel" into "#travel #trip"."""
    words = re.findall(r"\w+", text.lower())
    return [f"#{word}" for word in dict.fromkeys(words)]  # dict.fromkeys removes repeats
```

- `\w+` finds each word and ignores commas and # signs.
- `dict.fromkeys` removes repeated words and keeps the order.

### Clean the hashtags

`captions/forms.py`

```python
def clean_hashtags(self):
    tags = tidy_hashtags(self.cleaned_data["hashtags"])
    if len(tags) > MAX_HASHTAGS:
        raise forms.ValidationError(f"Please use at most {MAX_HASHTAGS} hashtags.")
    return " ".join(tags)
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing post

`captions/views.py`

```python
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = PostForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Post updated.")
        return redirect("post_detail", pk=post.pk)
    context = {"form": form, "heading": "Edit post"}
```

- `instance=post` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`captions/views.py`

```python
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect("post_list")
    return render(request, "captions/confirm_delete.html", {"object": post})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- `Travel, trip travel` is saved as `#travel #trip`

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second post | Pass `instance=post` to the form. |
| Field becomes empty after saving | Your `clean_` method must return the value. |
| Deleting works from a plain link | Only delete inside `if request.method == "POST"`. |

## Quick quiz

1. What does CRUD mean?

   <details><summary>Answer</summary>Create, Read, Update, Delete.</details>

2. What does instance= do in a form?

   <details><summary>Answer</summary>It connects the form to an existing row.</details>

3. Why delete only with POST?

   <details><summary>Answer</summary>So a simple link or a web crawler cannot delete data.</details>

---

Next: [Part 10](../part-10/README.md)
