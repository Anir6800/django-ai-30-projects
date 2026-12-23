# Part 09: Edit, delete and validation

**Project:** Weather-Based Outfit Recommender | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check that every item makes sense.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

You buy a shirt, find it in the cupboard, repair a button, and one day give it away. Before you give it away, you check the pockets once more.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Item updated` shown on the next page.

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

Open http://127.0.0.1:8000/items/ in your browser.

## Build it yourself, step by step

1. Add `clean` and `clean_name` to `ItemForm`.
2. Write the `item_update` and `item_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `outfits/forms.py` | changed |
| `outfits/templates/outfits/base.html` | changed |
| `outfits/templates/outfits/confirm_delete.html` | new |
| `outfits/templates/outfits/item_detail.html` | changed |
| `outfits/urls.py` | changed |
| `outfits/views.py` | changed |

## Code explained

### Your own rules

`outfits/forms.py`

```python
def clean(self):
    data = super().clean()
    if data.get("kind") == "accessory" and data.get("warmth") == 5:
        raise forms.ValidationError("For an accessory, choose warmth 4 or less.")
    return data

def clean_name(self):
    name = self.cleaned_data["name"].strip()
    if len(name) < 3:
        raise forms.ValidationError("Please write a clear name, for example Blue Jeans.")
    return name
```

- `clean()` checks two fields together.
- `clean_name` checks one field. The name is `clean_` plus the field.
- Always return the cleaned value.

### Edit an existing item

`outfits/views.py`

```python
def item_update(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk)
    form = ItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Item updated.")
        return redirect("item_detail", pk=item.pk)
    return render(request, "outfits/form.html", {"form": form, "heading": "Edit item"})
```

- `instance=item` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`outfits/views.py`

```python
def item_delete(request, pk):
    item = get_object_or_404(ClothingItem, pk=pk)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Item deleted.")
        return redirect("item_list")
    return render(request, "outfits/confirm_delete.html", {"object": item})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form with the right occasions ticked
- A green message appears after each change
- A very short name shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second item | Pass `instance=item` to the form. |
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
