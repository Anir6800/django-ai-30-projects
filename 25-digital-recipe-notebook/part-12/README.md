# Part 12: Many ingredients in one form

**Project:** Digital Recipe Notebook | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Add, change and remove many ingredient rows on one page using a formset.

After this part you can:

- Create an inline formset
- Show many small forms in one table
- Save and delete linked rows together

## The idea in simple words

At a bank you do not fill a new form for every note you deposit. One slip has many lines. A formset is one slip with many lines, sent together.

- **Formset:** Many copies of the same small form on one page.
- **Inline formset:** A formset whose rows all belong to one parent, here one recipe.
- **Management form:** Hidden fields that tell Django how many rows were sent.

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

Open http://127.0.0.1:8000/recipes/add/ in your browser.

## Build it yourself, step by step

1. Write `IngredientForm` and `IngredientFormSet` in `forms.py`.
2. Write the `recipe_ingredients` view and URL.
3. Create `recipe_ingredients.html`.
4. After adding a recipe, redirect to its ingredients page.
5. Add an Edit ingredients button on the recipe page.

## Files in this part

| File | Status |
|---|---|
| `notebook/forms.py` | changed |
| `notebook/templates/notebook/recipe_detail.html` | changed |
| `notebook/templates/notebook/recipe_ingredients.html` | new |
| `notebook/urls.py` | changed |
| `notebook/views.py` | changed |

## Code explained

### One small form, many times

`notebook/forms.py`

```python
class IngredientForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = ["amount", "unit", "name"]


IngredientFormSet = forms.inlineformset_factory(
    Recipe, Ingredient, form=IngredientForm, extra=5, max_num=30
)
```

- `extra=5` shows five empty rows each time.
- `max_num=30` stops a very long list.

### Save all rows together

`notebook/views.py`

```python
def recipe_ingredients(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    formset = IngredientFormSet(request.POST or None, instance=recipe)
    if request.method == "POST" and formset.is_valid():
        formset.save()
        messages.success(request, "Ingredients saved.")
        return redirect("recipe_detail", pk=recipe.pk)
    context = {"recipe": recipe, "formset": formset}
    return render(request, "notebook/recipe_ingredients.html", context)
```

- `instance=recipe` connects every row to this recipe.
- `formset.save()` adds, changes and deletes rows.
- Only the owner can open this page.

### The formset in HTML

`notebook/templates/notebook/recipe_ingredients.html`

```html
<form method="post" class="card card-body">
  {% csrf_token %}
  {{ formset.management_form }}
  {{ formset.non_form_errors }}
  {% for form in formset %}
  {% for hidden in form.hidden_fields %}{{ hidden }}{% endfor %}
  <div class="row g-2 mb-2">
```

- `management_form` is required.
- The hidden fields carry the number of each saved row.

## Expected output

- A new recipe opens a page with five empty rows
- Saved rows appear on the recipe page
- Ticking Delete removes only that row

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `ManagementForm data is missing` | Add `{{ formset.management_form }}` inside the form tag. |
| Old rows are saved again as new rows | Print the hidden fields of every form. |
| A row with only a name is refused | This is correct. Every ingredient needs an amount. |

## Quick quiz

1. What is a formset?

   <details><summary>Answer</summary>A group of the same form, shown many times on one page.</details>

2. What does extra=5 mean?

   <details><summary>Answer</summary>Five empty rows are shown for new data.</details>

3. Why do we need the management form?

   <details><summary>Answer</summary>It tells Django how many forms were sent.</details>

---

Next: [Part 13](../part-13/README.md)
