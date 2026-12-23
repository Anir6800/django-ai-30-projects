# Part 09: Edit, delete and validation

**Project:** Blood Donor Finder | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and check phone number, date and permission.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Consent:** The person clearly says yes before we show their data.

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

Open http://127.0.0.1:8000/donors/ in your browser.

## Build it yourself, step by step

1. Add the three `clean_` methods to `DonorForm`.
2. Write the `donor_update` and `donor_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `donors/forms.py` | changed |
| `donors/templates/donors/base.html` | changed |
| `donors/templates/donors/confirm_delete.html` | new |
| `donors/templates/donors/donor_detail.html` | changed |
| `donors/urls.py` | changed |
| `donors/views.py` | changed |

## Code explained

### Check the phone number

`donors/forms.py`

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

### Ask for permission

`donors/forms.py`

```python
def clean_consent(self):
    if not self.cleaned_data["consent"]:
        raise forms.ValidationError("We can list you only with your permission.")
    return True
```

- No tick means no listing.
- The user can delete the profile at any time.

### Edit an existing donor

`donors/views.py`

```python
def donor_update(request, pk):
    donor = get_object_or_404(Donor, pk=pk)
    form = DonorForm(request.POST or None, instance=donor)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Donor updated.")
        return redirect("donor_detail", pk=donor.pk)
    context = {"form": form, "heading": "Edit donor"}
    return render(request, "donors/form.html", context)
```

- `instance=donor` fills the form with old data.
- `save()` changes that row and does not add a new one.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- A 5-digit phone number shows an error

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second donor | Pass `instance=donor` to the form. |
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
