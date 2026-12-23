# Part 12: Leaf photo and simple questions

**Project:** Image-Based Plant Identifier | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let a user upload a leaf photo, answer four questions about the leaf and keep both private.

After this part you can:

- Accept photo uploads safely
- Ask questions with a Not sure answer
- Send private photos through a view

## The idea in simple words

A doctor looks at you and also asks questions. One photo cannot show the size or the smell of a leaf, so our app asks the user too.

- **Pillow:** A Python library that opens, changes and saves pictures.
- **Not sure:** An honest empty answer. It is better than a wrong guess.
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
5. Create both forms, the six views and their URLs.
6. Create the three templates.
7. Test with the photos in the `samples` folder.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `plantid/admin.py` | changed |
| `plantid/forms.py` | changed |
| `plantid/migrations/0003_leaf_photo.py` | new |
| `plantid/models.py` | changed |
| `plantid/services/__init__.py` | new |
| `plantid/services/photos.py` | new |
| `plantid/static/plantid/style.css` | changed |
| `plantid/templates/plantid/base.html` | changed |
| `plantid/templates/plantid/leaf_detail.html` | new |
| `plantid/templates/plantid/leaf_list.html` | new |
| `plantid/templates/plantid/leaf_upload.html` | new |
| `plantid/urls.py` | changed |
| `plantid/views.py` | changed |
| `requirements.txt` | changed |
| `samples/hibiscus_leaf.jpg` | new |
| `samples/mango_leaf.jpg` | new |
| `samples/money_plant_leaf.jpg` | new |
| `samples/neem_leaf.jpg` | new |

## Code explained

### Open the photo safely

`plantid/services/photos.py`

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

### Two forms, one list of questions

`plantid/forms.py`

```python
class AnswerForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = LeafPhoto
        fields = ["leaf_shape", "leaf_edge", "leaf_size", "leaf_smell", "note"]


class LeafForm(AnswerForm):
    """The same questions plus the photo."""

    class Meta(AnswerForm.Meta):
        fields = ["photo", *AnswerForm.Meta.fields]
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}
```

- `LeafForm` gets everything from `AnswerForm` and adds the photo.
- `AnswerForm` alone is used to change the answers later.

### Send the photo only to its owner

`plantid/views.py`

```python
def leaf_photo(request, pk):
    return send_photo(get_object_or_404(LeafPhoto, pk=pk, owner=request.user).photo)
```

- The search includes `owner=request.user`.
- The media folder itself is never public.

## Expected output

- Your leaf photo and your answers are on one page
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

2. Why do we ask for the size of the leaf?

   <details><summary>Answer</summary>A photo does not show the real size of a thing.</details>

3. Why do we open the photo and not only check its name?

   <details><summary>Answer</summary>Anyone can rename a file to .jpg.</details>

---

Next: [Part 13](../part-13/README.md)
