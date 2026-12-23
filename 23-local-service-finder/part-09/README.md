# Part 09: Edit, delete and validation

**Project:** Local Service Finder | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check the phone number and the price.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Saved` shown on the next page.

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

Open http://127.0.0.1:8000/providers/ in your browser.

## Build it yourself, step by step

1. Add `clean_phone` and `clean_rate` to `ProviderForm`.
2. Write the `provider_update` and `provider_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `services_app/forms.py` | changed |
| `services_app/templates/services_app/base.html` | changed |
| `services_app/templates/services_app/confirm_delete.html` | new |
| `services_app/templates/services_app/provider_detail.html` | changed |
| `services_app/urls.py` | changed |
| `services_app/views.py` | changed |

## Code explained

### Your own rule

`services_app/forms.py`

```python
def clean_phone(self):
    phone = self.cleaned_data["phone"].replace(" ", "")
    if len(phone) != 10 or not phone.isdigit():
        raise forms.ValidationError("Please write a 10-digit phone number.")
    return phone
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing provider

`services_app/views.py`

```python
def provider_update(request, pk):
    provider = get_object_or_404(Provider, pk=pk)
    form = ProviderForm(request.POST or None, instance=provider)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Provider updated.")
        return redirect("provider_detail", pk=provider.pk)
    context = {"form": form, "heading": "Edit provider"}
    return render(request, "services_app/form.html", context)
```

- `instance=provider` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`services_app/views.py`

```python
def provider_delete(request, pk):
    provider = get_object_or_404(Provider, pk=pk)
    if request.method == "POST":
        provider.delete()
        messages.success(request, "Provider deleted.")
        return redirect("provider_list")
    return render(request, "services_app/confirm_delete.html", {"object": provider})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A price of Rs 5 shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second provider | Pass `instance=provider` to the form. |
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
