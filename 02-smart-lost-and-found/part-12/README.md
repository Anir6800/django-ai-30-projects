# Part 12: Upload and check photos

**Project:** Smart Lost-and-Found Matcher | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Add a photo to each item, check it safely and save a small fingerprint of it for matching.

After this part you can:

- Accept photo uploads
- Check type and size, and remove hidden data
- Make a photo fingerprint with Pillow

## The idea in simple words

A guard at the gate does not trust the label on a box. He opens it and looks inside. We also open every photo to be sure that it is really a photo.

- **Pillow:** A Python library that opens, changes and saves pictures.
- **Hidden photo data:** Phones save the time and place inside a photo. Our new copy does not have it.
- **Average hash:** A short code for how a photo looks. Similar photos get similar codes.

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

Open http://127.0.0.1:8000/items/add/ in your browser.

## Build it yourself, step by step

1. Run `pip install Pillow` and add it to `requirements.txt`.
2. Set `MEDIA_ROOT` in settings.
3. Add `photo` and `photo_hash` to `Item`, then migrate.
4. Write `services/photos.py`.
5. Add `clean_photo` to the form and pass `request.FILES` in the views.
6. Write the `item_photo` view that sends the photo.
7. Test with `samples/lost_bottle.jpg`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `lostfound/forms.py` | changed |
| `lostfound/management/commands/seed_demo.py` | changed |
| `lostfound/migrations/0003_item_photo.py` | new |
| `lostfound/models.py` | changed |
| `lostfound/services/__init__.py` | new |
| `lostfound/services/photos.py` | new |
| `lostfound/static/lostfound/style.css` | changed |
| `lostfound/templates/lostfound/_photo.html` | new |
| `lostfound/templates/lostfound/item_detail.html` | changed |
| `lostfound/templates/lostfound/item_list.html` | changed |
| `lostfound/urls.py` | changed |
| `lostfound/views.py` | changed |
| `requirements.txt` | changed |
| `samples/black_backpack.jpg` | new |
| `samples/found_bottle.jpg` | new |
| `samples/keys.jpg` | new |
| `samples/lost_bottle.jpg` | new |

## Code explained

### Open the photo safely

`lostfound/services/photos.py`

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

`lostfound/services/photos.py`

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

### The photo fingerprint

`lostfound/services/photos.py`

```python
def fingerprint(photo):
    """Average hash: 64 bright-or-dark answers, saved as 16 letters."""
    small = photo.convert("L").resize((8, 8))
    pixels = list(small.tobytes())  # 64 numbers, 0 is black and 255 is white
    average = sum(pixels) / 64
    bits = "".join("1" if pixel > average else "0" for pixel in pixels)
    return f"{int(bits, 2):016x}"
```

- Make the photo grey and only 8 x 8 pixels.
- Each pixel answers one question: is it brighter than the average?

## Expected output

- Your item shows its photo in the list and on its page
- A text file renamed to `.jpg` is refused
- Guests see `Login to see the photo`

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The photo is not saved | Add `enctype="multipart/form-data"` to the form and `request.FILES` to the view. |
| `Cannot use ImageField because Pillow is not installed` | Run `pip install Pillow` in the virtual environment. |
| The photo is a broken picture on the page | Check the `item_photo` URL and log in first. |

## Quick quiz

1. Where does Django put uploaded files in a request?

   <details><summary>Answer</summary>request.FILES</details>

2. Why do we open the photo and not only check its name?

   <details><summary>Answer</summary>Anyone can rename a file to .jpg.</details>

3. Why do we remove hidden data from photos?

   <details><summary>Answer</summary>It can contain the exact place where the photo was taken.</details>

---

Next: [Part 13](../part-13/README.md)
