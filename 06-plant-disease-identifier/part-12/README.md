# Part 12: Upload and check leaf photos

**Project:** Plant Disease Identifier | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let a user upload a leaf photo, check it safely and keep it private.

After this part you can:

- Accept photo uploads
- Check type and size with Pillow
- Send private photos through a view

## The idea in simple words

A guard at the gate does not trust the label on a box. He opens it and looks inside. We also open every photo to be sure that it is really a photo.

- **Pillow:** A Python library that opens, changes and saves pictures.
- **Hidden photo data:** Phones save the time and place inside a photo. Our new copy does not have it.
- **Private file:** A file that only its owner can open. A view checks the user first.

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

Open http://127.0.0.1:8000/leaves/upload/ in your browser.

## Build it yourself, step by step

1. Run `pip install Pillow` and add it to `requirements.txt`.
2. Set `MEDIA_ROOT` in settings.
3. Create the `LeafPhoto` model and migrate.
4. Write `services/photos.py`.
5. Create `LeafForm`, the five views and their URLs.
6. Create the three templates.
7. Test with the photos in the `samples` folder.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `plantcare/admin.py` | changed |
| `plantcare/forms.py` | changed |
| `plantcare/migrations/0003_leaf_photo.py` | new |
| `plantcare/models.py` | changed |
| `plantcare/services/__init__.py` | new |
| `plantcare/services/photos.py` | new |
| `plantcare/static/plantcare/style.css` | changed |
| `plantcare/templates/plantcare/base.html` | changed |
| `plantcare/templates/plantcare/leaf_detail.html` | new |
| `plantcare/templates/plantcare/leaf_list.html` | new |
| `plantcare/templates/plantcare/leaf_upload.html` | new |
| `plantcare/urls.py` | changed |
| `plantcare/views.py` | changed |
| `requirements.txt` | changed |
| `samples/brown_spots_leaf.jpg` | new |
| `samples/healthy_leaf.jpg` | new |
| `samples/white_powder_leaf.jpg` | new |
| `samples/yellow_leaf.jpg` | new |

## Code explained

### Open the photo safely

`plantcare/services/photos.py`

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

`plantcare/services/photos.py`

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

### Send the photo only to its owner

`plantcare/views.py`

```python
def leaf_photo(request, pk):
    return send_photo(get_object_or_404(LeafPhoto, pk=pk, owner=request.user).photo)
```

- The search includes `owner=request.user`.
- The media folder itself is never public.

## Expected output

- Your leaf photo is visible on its page
- A text file renamed to `.jpg` is refused
- Another user gets a 404 for your photo address

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `This field is required` for the photo | Add `enctype="multipart/form-data"` to the form tag. |
| `Cannot use ImageField because Pillow is not installed` | Run `pip install Pillow` in the virtual environment. |
| The photo is a broken picture on the page | Check the `leaf_photo` URL and that you are logged in. |

## Quick quiz

1. Where does Django put uploaded files in a request?

   <details><summary>Answer</summary>request.FILES</details>

2. Why do we open the photo and not only check its name?

   <details><summary>Answer</summary>Anyone can rename a file to .jpg.</details>

3. Why do we remove hidden data from photos?

   <details><summary>Answer</summary>It can contain the exact place where the photo was taken.</details>

---

Next: [Part 13](../part-13/README.md)
