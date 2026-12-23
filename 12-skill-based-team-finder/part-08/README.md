# Part 08: Forms: add an idea

**Project:** Skill-Based Team Finder | **Day 8 of 20** | Slides: `lesson-08.pptx` | Task: `TASK.txt`

## Goal

Let visitors add a project idea and tick the skills it needs.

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

Open http://127.0.0.1:8000/ideas/add/ in your browser.

## Build it yourself, step by step

1. Create `teams/forms.py` with `IdeaForm`.
2. Write the `idea_create` view.
3. Add `ideas/add/` to `urls.py`.
4. Create `form.html` and `_fields.html`.
5. Add a button on the list page.

## Files in this part

| File | Status |
|---|---|
| `teams/forms.py` | new |
| `teams/static/teams/style.css` | changed |
| `teams/templates/teams/_fields.html` | new |
| `teams/templates/teams/form.html` | new |
| `teams/templates/teams/idea_list.html` | changed |
| `teams/urls.py` | changed |
| `teams/views.py` | changed |

## Code explained

### The form class

`teams/forms.py`

```python
class IdeaForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ProjectIdea
        fields = ["title", "topic", "summary", "skills"]
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 4}),
            "skills": forms.CheckboxSelectMultiple(),
        }
```

- Only the listed `fields` appear.
- `CheckboxSelectMultiple` shows one checkbox for each skill.

### Show, check, save

`teams/views.py`

```python
def idea_create(request):
    form = IdeaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        idea = form.save()
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Add a project idea"}
```

- First visit: an empty form.
- After submit: `is_valid()` checks the data.
- `redirect` stops a double save on refresh.

### The form in HTML

`teams/templates/teams/form.html`

```html
<form method="post" enctype="multipart/form-data" class="card card-body">
  {% csrf_token %}
  {% include "teams/_fields.html" %}
  <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
</form>
```

- `{% csrf_token %}` is required for every POST form.
- `include` reuses the field layout in all forms.

## Expected output

- The form shows Title, Topic, Summary and skill checkboxes
- Saving opens the new idea's page
- An idea without a title or skill is not accepted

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
