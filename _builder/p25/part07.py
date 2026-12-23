from common import L7, list_detail
from text import K


def code(o):
    o = K.ops(o)
    list_detail(o, [("Write your recipes", "Add ingredients with amounts."), ("Plan the week", "Choose a dish and the number of people."), ("Go shopping", "Tick each item when you buy it.")],
        card='''
        <h2 class="h5 mb-1">{{ recipe.title }}</h2>
        <p class="text-secondary mb-2">
          {{ recipe.get_meal_display }} | {{ recipe.minutes }} minutes | Serves {{ recipe.servings }}
        </p>
''', detail='''
    <h1 class="h3">{{ recipe.title }}</h1>
    <p class="text-secondary">
      {{ recipe.get_meal_display }} | {{ recipe.minutes }} minutes | Serves {{ recipe.servings }}
    </p>
    <h2 class="h5">Ingredients</h2>
    <ul>
      {% for item in recipe.ingredients.all %}
      <li>{{ item }}</li>
      {% empty %}
      <li>No ingredients yet</li>
      {% endfor %}
    </ul>
    <h2 class="h5">Steps</h2>
    <ol>{% for line in recipe.step_lines %}<li>{{ line }}</li>{% endfor %}</ol>
''', heading="Recipes")
    o.replace("notebook/models.py", '''        return self.title

''', '''        return self.title

    def step_lines(self):
        return [line.strip() for line in self.steps.splitlines() if line.strip()]

''')


LESSON = K.lesson(L7,
    analogy="The list page is the index at the front of a recipe notebook. The detail page is the full recipe. The number (pk) works like a page number.",
    code=L7["code"][:2] + [("notebook/templates/notebook/recipe_detail.html", "Ingredients</h2>", 8, "Show the linked rows", ["`recipe.ingredients.all` reads the ingredients of this recipe only.", "`<ul>` makes bullets and `<ol>` makes numbers."])],
    build=["Write `recipe_list` and `recipe_detail` in `views.py`.", "Add two paths to `urls.py`.", "Add `step_lines` to the Recipe model.", "Create `recipe_list.html` and `recipe_detail.html`.", "Add a Recipes link to the menu."],
    expected=["`/recipes/` shows ten recipe cards", "Read more opens ingredients with amounts and numbered steps", "`/recipes/999/` shows Page not found"])
