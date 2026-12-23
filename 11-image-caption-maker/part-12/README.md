# Part 12: Upload and check photos

**Project:** Image Caption and Hashtag Maker | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Add a photo to each post, check it safely and show it only to the right people.

After this part you can:

- Accept photo uploads
- Check type and size, and remove hidden data
- Send photos through a view

## The idea in simple words

A guard at the gate does not trust the label on a box. He opens it and looks inside. We also open every photo to be sure that it is really a photo.

- **Pillow:** A Python library that opens, changes and saves pictures.
- **Hidden photo data:** Phones save the time and place inside a photo. Our new copy does not have it.
- **ImageField:** A model field for pictures. The file goes to the disk, and its name goes to the database.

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

Open http://127.0.0.1:8000/posts/add/ in your browser.

## Build it yourself, step by step

1. Run `pip install Pillow` and add it to `requirements.txt`.
2. Set `MEDIA_ROOT` in settings.
3. Add `photo` to `Post`, then migrate.
4. Write `services/photos.py`.
5. Add `clean_photo` to the form and pass `request.FILES` in the views.
6. Write the `post_photo` view that sends the photo.
7. Test with `samples/sunset.jpg`.

## Files in this part

| File | Status |
|---|---|
| `captions/forms.py` | changed |
| `captions/management/commands/seed_demo.py` | changed |
| `captions/migrations/0003_post_photo.py` | new |
| `captions/models.py` | changed |
| `captions/services/__init__.py` | new |
| `captions/services/photos.py` | new |
| `captions/static/captions/style.css` | changed |
| `captions/templates/captions/_photo.html` | new |
| `captions/templates/captions/post_detail.html` | changed |
| `captions/templates/captions/post_list.html` | changed |
| `captions/urls.py` | changed |
| `captions/views.py` | changed |
| `config/settings.py` | changed |
| `requirements.txt` | changed |
| `samples/beach.jpg` | new |
| `samples/food.jpg` | new |
| `samples/sunset.jpg` | new |

## Code explained

### Open the photo safely

`captions/services/photos.py`

```python
uploaded_file.seek(0)
photo = Image.open(uploaded_file, formats=FORMATS)
if photo.width * photo.height > MAX_PIXELS:
    raise PhotoError("The photo has too many pixels. Please use a smaller one.")
# Turn the photo the right way up. Reading all pixels also finds damaged files.
return ImageOps.exif_transpose(photo).convert("RGB")
```

- Only JPG, PNG and WEBP are allowed.
- `convert` reads every pixel, so a damaged file is found here.
- Never trust only the file name.

### Save a clean copy

`captions/services/photos.py`

```python
def make_copy(photo):
    """A new JPEG has no hidden data, such as the place where the photo was taken."""
    small = photo.copy()
    small.thumbnail((MAX_SIDE, MAX_SIDE))
    buffer = BytesIO()
    small.save(buffer, "JPEG", quality=85)
    return ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.jpg")
```

- The copy is at most 1200 pixels wide or high.
- Hidden data such as the location is gone.
- `uuid4` gives a file name nobody can guess.

### Use both steps in the form

`captions/forms.py`

```python
def clean_photo(self):
    file = self.cleaned_data["photo"]
    if "photo" not in self.changed_data or not file:
        return file  # no new photo was chosen
    try:
        return make_copy(open_photo(file))
    except PhotoError as error:
        raise forms.ValidationError(str(error))
```

- When you edit a post and choose no new photo, the old one stays.
- A photo problem becomes a friendly form error.

## Expected output

- Your post shows its photo in the list and on its page
- A text file renamed to `.jpg` is refused
- Another user cannot open the photo address of your post

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The photo is not saved | Add `enctype="multipart/form-data"` to the form and `request.FILES` to the view. |
| `Cannot use ImageField because Pillow is not installed` | Run `pip install Pillow` in the virtual environment. |
| The photo is a broken picture on the page | Check the `post_photo` URL. |

## Quick quiz

1. Where does Django put uploaded files in a request?

   <details><summary>Answer</summary>request.FILES</details>

2. Why do we open the photo and not only check its name?

   <details><summary>Answer</summary>Anyone can rename a file to .jpg.</details>

3. Why do we remove hidden data from photos?

   <details><summary>Answer</summary>It can contain the exact place where the photo was taken.</details>

---

Next: [Part 13](../part-13/README.md)
