# Part 08: Forms: write an entry

**Project:** Mental Wellness Journal | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Add a check-in form for mood, feelings and text, and a help page that is easy to find.

After this part you can:

- Create a ModelForm
- Use radio buttons and checkboxes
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

Open http://127.0.0.1:8000/entries/add/ in your browser.

## Build it yourself, step by step

1. Create `journal/forms.py` with `EntryForm`.
2. Write the `entry_create` view.
3. Add `entries/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button on the journal page.
6. Create the help page and link it in the footer.

## Files in this part

| File | Status |
|---|---|
| `journal/forms.py` | new |
| `journal/static/journal/style.css` | changed |
| `journal/templates/journal/_contacts.html` | new |
| `journal/templates/journal/_fields.html` | new |
| `journal/templates/journal/base.html` | changed |
| `journal/templates/journal/entry_list.html` | changed |
| `journal/templates/journal/form.html` | new |
| `journal/templates/journal/help.html` | new |
| `journal/urls.py` | changed |
| `journal/views.py` | changed |

## Code explained

### The check-in form

`journal/forms.py`

```python
class EntryForm(BootstrapMixin, forms.ModelForm):
    mood = forms.TypedChoiceField(
        label="How are you?", choices=Entry.MOODS, coerce=int, widget=forms.RadioSelect)
    feelings = forms.MultipleChoiceField(
        choices=Entry.FEELINGS, required=False, widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Entry
        fields = ["date", "mood", "feelings", "text"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "text": forms.Textarea(attrs={"rows": 6}),
        }
```

- `RadioSelect` shows all five moods at once.
- Feelings are optional: `required=False`.

### Show, check, save

`journal/views.py`

```python
def entry_create(request):
    form = EntryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        entry = form.save()
        return redirect("entry_detail", pk=entry.pk)
    context = {"form": form, "heading": "Add an entry"}
    return render(request, "journal/form.html", context)
```

- First visit: an empty form with today's date.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`journal/templates/journal/form.html`

```html
<form method="post" enctype="multipart/form-data" class="card card-body">
  {% csrf_token %}
  {% include "journal/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows the date, five moods, feelings and a text box
- Saving opens the new entry
- `/help/` shows Tele-MANAS 14416 and 112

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
