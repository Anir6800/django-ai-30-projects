from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    V, F = "notebook/views.py", "notebook/forms.py"
    o.replace(F, "import Recipe\n", "import Ingredient, Recipe\n")
    o.append(F, '''

class IngredientForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = ["amount", "unit", "name"]


IngredientFormSet = forms.inlineformset_factory(
    Recipe, Ingredient, form=IngredientForm, extra=5, max_num=30
)
''')
    o.replace(V, "import RecipeForm, SignUpForm\n", "import IngredientFormSet, RecipeForm, SignUpForm\n")
    o.replace(V, '''        messages.success(request, "Recipe added.")
        return redirect("recipe_detail", pk=recipe.pk)
''', '''        messages.success(request, "Recipe added. Now add the ingredients.")
        return redirect("recipe_ingredients", pk=recipe.pk)
''')
    o.append(V, '''

@login_required
def recipe_ingredients(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk, owner=request.user)
    formset = IngredientFormSet(request.POST or None, instance=recipe)
    if request.method == "POST" and formset.is_valid():
        formset.save()
        messages.success(request, "Ingredients saved.")
        return redirect("recipe_detail", pk=recipe.pk)
    context = {"recipe": recipe, "formset": formset}
    return render(request, "notebook/recipe_ingredients.html", context)
''')
    o.urls("recipe_delete", 'path("recipes/<int:pk>/ingredients/", views.recipe_ingredients, name="recipe_ingredients")')
    o.write("@T@recipe_ingredients.html", '''
{% extends "notebook/base.html" %}

{% block title %}Ingredients | Recipe Notebook{% endblock %}

{% block content %}
<a href="{% url 'recipe_detail' recipe.pk %}">Back to {{ recipe.title }}</a>
<h1 class="h3 mt-3">Ingredients of {{ recipe.title }}</h1>
<p class="text-secondary">Write the amounts for {{ recipe.servings }} people. Empty rows are ignored.</p>
<form method="post" class="card card-body">
  {% csrf_token %}
  {{ formset.management_form }}
  {{ formset.non_form_errors }}
  {% for form in formset %}
  {% for hidden in form.hidden_fields %}{{ hidden }}{% endfor %}
  <div class="row g-2 mb-2">
    {% for field in form.visible_fields %}
    <div class="{% if field.name == 'name' %}col-md-6{% elif field.name == 'DELETE' %}col-md-2 pt-2{% else %}col-6 col-md-2{% endif %}">
      <label class="{% if field.name == 'DELETE' %}me-1{% else %}visually-hidden{% endif %}"
             for="{{ field.id_for_label }}">{{ field.label }}</label>
      {{ field }}
      {% for error in field.errors %}<div class="text-danger small">{{ error }}</div>{% endfor %}
    </div>
    {% endfor %}
  </div>
  {% endfor %}
  <button class="btn btn-brand mt-2" type="submit">Save ingredients</button>
</form>
{% endblock %}
''')
    o.replace("@T@recipe_detail.html", '''    <a class="btn btn-outline-secondary btn-sm"''', '''    <a class="btn btn-brand btn-sm" href="{% url 'recipe_ingredients' recipe.pk %}">Edit ingredients</a>
    <a class="btn btn-outline-secondary btn-sm"''')


LESSON = K.lesson(
    title="Many ingredients in one form",
    goal="Add, change and remove many ingredient rows on one page using a formset.",
    outcomes=["Create an inline formset", "Show many small forms in one table", "Save and delete linked rows together"],
    analogy="At a bank you do not fill a new form for every note you deposit. One slip has many lines. A formset is one slip with many lines, sent together.",
    concepts=[("Formset", "Many copies of the same small form on one page."),
              ("Inline formset", "A formset whose rows all belong to one parent, here one recipe."),
              ("Management form", "Hidden fields that tell Django how many rows were sent.")],
    code=[("notebook/forms.py", "class IngredientForm", 9, "One small form, many times", ["`extra=5` shows five empty rows each time.", "`max_num=30` stops a very long list."]),
          ("notebook/views.py", "def recipe_ingredients", 10, "Save all rows together", ["`instance=recipe` connects every row to this recipe.", "`formset.save()` adds, changes and deletes rows.", "Only the owner can open this page."]),
          ("notebook/templates/notebook/recipe_ingredients.html", "<form", 7, "The formset in HTML", ["`management_form` is required.", "The hidden fields carry the number of each saved row."])],
    run=RUN, open="http://127.0.0.1:8000/recipes/add/",
    build=["Write `IngredientForm` and `IngredientFormSet` in `forms.py`.", "Write the `recipe_ingredients` view and URL.", "Create `recipe_ingredients.html`.", "After adding a recipe, redirect to its ingredients page.", "Add an Edit ingredients button on the recipe page."],
    expected=["A new recipe opens a page with five empty rows", "Saved rows appear on the recipe page", "Ticking Delete removes only that row"],
    mistakes=[("`ManagementForm data is missing`", "Add `{{ formset.management_form }}` inside the form tag."),
              ("Old rows are saved again as new rows", "Print the hidden fields of every form."),
              ("A row with only a name is refused", "This is correct. Every ingredient needs an amount.")],
    task=["Create a formset for ingredients.", "Show amount, unit and name in one row.", "Save, change and delete rows on one page.", "Allow only the owner of the recipe."],
    done=["You can add five ingredients with one click on Save", "A negative amount is refused with a message"],
    extra="Add a Copy button that copies a sample recipe into the user's own notebook.",
    quiz=[("What is a formset?", "A group of the same form, shown many times on one page."),
          ("What does extra=5 mean?", "Five empty rows are shown for new data."),
          ("Why do we need the management form?", "It tells Django how many forms were sent.")])
