from common import L7, list_detail
from text import K


def code(o):
    o = K.ops(o)
    list_detail(o, [("Tell us your diet", "Set your diet and allergies once."), ("Type your ingredients", "Example: rice, onion, tomato."), ("Start cooking", "See the match and what is missing.")],
        card='''
        <h2 class="h5 mb-1">{{ recipe.title }}</h2>
        <p class="text-secondary mb-2">{{ recipe.get_diet_display }} | {{ recipe.minutes }} minutes</p>
''', detail='''
    <h1 class="h3">{{ recipe.title }}</h1>
    <p class="text-secondary">
      {{ recipe.get_diet_display }} | {{ recipe.minutes }} minutes | Serves {{ recipe.servings }}
    </p>
    <h2 class="h5">Ingredients</h2>
    <ul>{% for line in recipe.ingredient_lines %}<li>{{ line }}</li>{% endfor %}</ul>
    <h2 class="h5">Steps</h2>
    <ol>{% for line in recipe.step_lines %}<li>{{ line }}</li>{% endfor %}</ol>
''', heading="Recipes")
    o.append("recipes/models.py", '''
    def ingredient_lines(self):
        return [line.strip() for line in self.ingredients.splitlines() if line.strip()]

    def step_lines(self):
        return [line.strip() for line in self.steps.splitlines() if line.strip()]
''')


LESSON = K.lesson(L7,
    analogy="A list page is the menu card of a restaurant and a detail page is the full recipe in the kitchen. The number (pk) tells the cook which dish you want.",
    code=L7["code"][:2] + [("recipes/models.py", "def ingredient_lines", 5, "Text lines become a list", ["`splitlines()` cuts the text at every new line.", "The template loops over this list to make bullet points."])],
    build=["Write `recipe_list` and `recipe_detail` in `views.py`.", "Add two paths to `urls.py`.", "Add `ingredient_lines` and `step_lines` to the model.", "Create `recipe_list.html` and `recipe_detail.html`.", "Add a Recipes link to the menu."],
    expected=["`/recipes/` shows 14 recipe cards", "Read more opens the ingredients and numbered steps", "`/recipes/999/` shows Page not found"])
