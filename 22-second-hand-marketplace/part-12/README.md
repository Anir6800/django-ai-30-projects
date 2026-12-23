# Part 12: Up to four photos per product

**Project:** Second-Hand Product Marketplace | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let the seller add up to four safe photos to each product and show them to every visitor.

After this part you can:

- Accept photo uploads safely
- Link many photos to one product
- Delete the files together with the product

## The idea in simple words

A buyer in a shop turns the item around and looks from all sides. Four photos let an online buyer do nearly the same.

- **Pillow:** A Python library that opens, changes and saves pictures.
- **Hidden photo data:** Phones save the time and place inside a photo. Our new copy does not have it.
- **prefetch_related:** Reads the photos of all products in one extra query, not one query for each.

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

Open http://127.0.0.1:8000/products/mine/ in your browser.

## Build it yourself, step by step

1. Run `pip install Pillow` and add it to `requirements.txt`.
2. Set `MEDIA_ROOT` in settings.
3. Create the `ProductPhoto` model and migrate.
4. Write `services/photos.py` and `PhotoForm`.
5. Write the views to add, show and delete photos.
6. Show the first photo in the list.
7. Test with the photos in the `samples` folder.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `market/admin.py` | changed |
| `market/forms.py` | changed |
| `market/management/commands/seed_demo.py` | changed |
| `market/migrations/0003_product_photo.py` | new |
| `market/models.py` | changed |
| `market/services/__init__.py` | new |
| `market/services/photos.py` | new |
| `market/static/market/style.css` | changed |
| `market/templates/market/_photo.html` | new |
| `market/templates/market/product_detail.html` | changed |
| `market/templates/market/product_list.html` | changed |
| `market/templates/market/product_photos.html` | new |
| `market/urls.py` | changed |
| `market/views.py` | changed |
| `requirements.txt` | changed |
| `samples/bicycle.jpg` | new |
| `samples/books.jpg` | new |
| `samples/chair.jpg` | new |
| `samples/laptop.jpg` | new |
| `samples/phone.jpg` | new |

## Code explained

### Open the photo safely

`market/services/photos.py`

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

### Two rules in one place

`market/forms.py`

```python
def clean_photo(self):
    if self.instance.product.photos.count() >= ProductPhoto.MAX_PER_PRODUCT:
        raise forms.ValidationError("A product can have 4 photos. Delete one first.")
    try:
        return make_copy(open_photo(self.cleaned_data["photo"]))
    except PhotoError as error:
        raise forms.ValidationError(str(error))
```

- First we count: four photos are enough.
- `make_copy` saves a new, smaller photo without the location.

### Add a photo to your own product

`market/views.py`

```python
def product_photos(request, pk):
    product = get_object_or_404(Product, pk=pk, owner=request.user)
    new_photo = ProductPhoto(product=product)
    form = PhotoForm(request.POST or None, request.FILES or None, instance=new_photo)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Photo added.")
        return redirect("product_photos", pk=product.pk)
    context = {"product": product, "form": form}
```

- Only the owner can open this page.
- The form gets a new photo that already knows its product.

## Expected output

- After adding a product you come to its photo page
- A fifth photo is refused
- A text file renamed to `.jpg` is refused

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `This field is required` for the photo | Add `enctype="multipart/form-data"` to the form tag. |
| `Cannot use ImageField because Pillow is not installed` | Run `pip install Pillow` in the virtual environment. |
| The photo is a broken picture on the page | Check the `photo_file` URL. |

## Quick quiz

1. Where does Django put uploaded files in a request?

   <details><summary>Answer</summary>request.FILES</details>

2. Why do photos have their own table?

   <details><summary>Answer</summary>One product can have many photos.</details>

3. Why do we remove hidden data from photos?

   <details><summary>Answer</summary>It can contain the exact place of the seller's home.</details>

---

Next: [Part 13](../part-13/README.md)
