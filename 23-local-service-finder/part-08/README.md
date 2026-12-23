# Part 08: Forms: offer a service

**Project:** Local Service Finder | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let people offer their own service with a safe, checked form.

After this part you can:

- Create a ModelForm
- Handle GET and POST in one view
- Protect a form with a CSRF token

## The idea in simple words

A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.

- **ModelForm:** A form that Django builds from a model.
- **GET and POST:** GET asks to see a page. POST sends data to be saved.
- **CSRF token:** A secret value that proves the form came from your own website.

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

Open http://127.0.0.1:8000/providers/add/ in your browser.

## Build it yourself, step by step

1. Create `services_app/forms.py` with `ProviderForm`.
2. Write the `provider_create` view.
3. Add `providers/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button on the list page.

## Files in this part

| File | Status |
|---|---|
| `services_app/forms.py` | new |
| `services_app/templates/services_app/_fields.html` | new |
| `services_app/templates/services_app/form.html` | new |
| `services_app/templates/services_app/provider_list.html` | changed |
| `services_app/urls.py` | changed |
| `services_app/views.py` | changed |

## Code explained

### The form class

`services_app/forms.py`

```python
class ProviderForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Provider
        fields = ["name", "category", "area", "rate", "experience", "about", "phone"]
        widgets = {
            "about": forms.Textarea(attrs={"rows": 3}),
            "phone": forms.TextInput(attrs={"inputmode": "numeric"}),
        }
```

- Only the listed `fields` appear.
- `rows` sets the height of the text box.
- `inputmode` opens the number keys on a phone.

### Show, check, save

`services_app/views.py`

```python
def provider_create(request):
    form = ProviderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        provider = form.save()
        return redirect("provider_detail", pk=provider.pk)
    context = {"form": form, "heading": "Offer a service"}
    return render(request, "services_app/form.html", context)
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`services_app/templates/services_app/form.html`

```html
<form method="post" class="card card-body">
  {% csrf_token %}
  {% include "services_app/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows all provider details
- Saving opens the new provider's page
- A missing category is not accepted

![Part 8 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `CSRF verification failed` | Add `{% csrf_token %}` inside the form tag. |
| Nothing is saved | Check that the form has `method="post"`. |
| Form has no style | Check that `BootstrapMixin` is written before `forms.ModelForm`. |

## Quick quiz

1. Which method is used to send form data for saving?

   <details><summary>Answer</summary>POST</details>

2. What does is_valid() do?

   <details><summary>Answer</summary>It checks all fields and collects the errors.</details>

3. Why redirect after saving?

   <details><summary>Answer</summary>So a page refresh does not send the form again.</details>

---

Next: [Part 09](../part-09/README.md)
