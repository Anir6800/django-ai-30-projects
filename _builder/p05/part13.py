from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    V, F = "recipes/views.py", "recipes/forms.py"
    o.write("recipes/services/__init__.py", "")
    o.write("recipes/services/finder.py", '''
"""Compares the food you have with every recipe. No AI needed."""
import re

LEVEL = {"vegan": 0, "veg": 1, "egg": 2, "nonveg": 3}


def split_names(text):
    """Turns "Rice, Onions" or one name per line into ["rice", "onions"]."""
    parts = [part.split(" - ")[0].strip() for part in re.split(r"[,\\n]", text.lower())]
    return [part for part in parts if part]


def build_index(ingredients):
    """Every name and other name points to its ingredient."""
    index = {}
    for food in ingredients:
        for name in [food.name] + split_names(food.aliases):
            index[name] = food
    return index


def find_food(name, index):
    # "onions" and "tomatoes" must also find onion and tomato.
    for form in (name, name.removesuffix("s"), name.removesuffix("es")):
        if form in index:
            return index[form]
    return None


def main_names(names, index):
    """Changes every other name to the main name: dahi becomes yogurt."""
    foods = {name: find_food(name, index) for name in names}
    return {food.name if food else name for name, food in foods.items()}


def reason_to_hide(recipe, names, index, diet, allergies):
    foods = [find_food(name, index) for name in names]
    known = [food for food in foods if food]
    level = max([LEVEL[recipe.diet]] + [LEVEL[food.diet] for food in known])
    if level > LEVEL[diet]:
        return "diet"
    if set(allergies) & {a for food in known for a in split_names(food.allergens)}:
        return "allergy"
    if allergies and len(known) < len(foods):
        return "unknown"  # we cannot check this recipe, so we do not show it
    return ""


def find_recipes(text, profile, recipes, ingredients, max_minutes=None):
    index = build_index(ingredients)
    typed = split_names(text)
    staples = main_names(split_names(profile.staples), index)
    have = main_names(typed, index) - staples
    results, hidden = [], {"diet": 0, "allergy": 0, "unknown": 0}
    for recipe in recipes:
        names = [line.split(" - ")[0].strip().lower() for line in recipe.ingredient_lines()]
        need = main_names(names, index) - staples
        found = need & have
        if not found or (max_minutes and recipe.minutes > max_minutes):
            continue
        reason = reason_to_hide(recipe, names, index, profile.diet, profile.allergies)
        if reason:
            hidden[reason] += 1
            continue
        results.append({
            "id": recipe.pk, "title": recipe.title, "minutes": recipe.minutes,
            "score": round(100 * len(found) / len(need)),
            "have": sorted(found), "missing": sorted(need - have),
        })
    results.sort(key=lambda r: (-r["score"], len(r["missing"]), r["minutes"]))
    not_known = [name for name in typed if not find_food(name, index)]
    return {"results": results[:8], "hidden": hidden, "not_known": not_known}
''')
    o.append(F, '''

class FindForm(BootstrapMixin, forms.Form):
    TIMES = [("", "Any time"), (15, "15 minutes or less"), (30, "30 minutes or less")]
    ingredients = forms.CharField(
        max_length=1000, label="What do you have at home?",
        widget=forms.Textarea(attrs={"rows": 4, "placeholder": "rice, onion, tomato"}),
        help_text="Separate with commas. Example: rice, onion, dahi",
    )
    max_minutes = forms.TypedChoiceField(
        choices=TIMES, coerce=int, empty_value=None, required=False, label="Cooking time"
    )

    def clean_ingredients(self):
        text = self.cleaned_data["ingredients"]
        if not split_names(text):
            raise forms.ValidationError("Type at least one ingredient.")
        return text
''')
    o.replace(F, "import ALLERGIES, FoodProfile, Recipe\n", "import ALLERGIES, FoodProfile, Recipe\nfrom .services.finder import split_names\n")
    o.replace(V, "import FoodProfileForm, RecipeForm, SignUpForm\nfrom .models import FoodProfile, Recipe\n", "import FindForm, FoodProfileForm, RecipeForm, SignUpForm\nfrom .models import FoodProfile, Ingredient, Recipe\nfrom .services.finder import find_recipes\n")
    o.append(V, '''

@login_required
def find(request):
    profile, created = FoodProfile.objects.get_or_create(owner=request.user)
    form = FindForm(request.POST or None)
    context = {"form": form, "profile": profile}
    if request.method == "POST" and form.is_valid():
        recipes = Recipe.objects.visible_to(request.user)
        data = form.cleaned_data
        context["result"] = find_recipes(
            data["ingredients"], profile, recipes, Ingredient.objects.all(), data["max_minutes"]
        )
    return render(request, "recipes/find.html", context)
''')
    o.urls("kitchen", 'path("find/", views.find, name="find")')
    o.write("@T@find.html", '''
{% extends "recipes/base.html" %}

{% block title %}Find recipes | Recipe Finder{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Find recipes</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "recipes/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find recipes</button>
    </form>
    <p class="mt-3">Diet: {{ profile.get_diet_display }}. Allergies: {{ profile.allergies|join:", "|default:"none" }}.
      <a href="{% url 'kitchen' %}">Change</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      {% include "recipes/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Type your ingredients. The matching recipes will appear here.</p>
    {% endif %}
  </div>
</div>
{% endblock %}
''')
    o.write("@T@_result.html", '''
{% if result.not_known %}
  <div class="alert alert-warning">We do not know these words: {{ result.not_known|join:", " }}. Check the spelling.</div>
{% endif %}
{% for item in result.results %}
<div class="card card-body mb-2 py-2">
  <div class="d-flex justify-content-between align-items-center">
    <a class="fw-semibold" href="{% url 'recipe_detail' item.id %}">{{ item.title }}</a>
    <span><small class="text-secondary me-2">{{ item.minutes }} min</small><strong class="score">{{ item.score }}%</strong></span>
  </div>
  <div class="progress my-1" style="height: 6px" role="progressbar" aria-label="Match"
       aria-valuenow="{{ item.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ item.score }}%; background: var(--brand)"></div>
  </div>
  <div>
    {% for name in item.have %}<span class="badge text-bg-success me-1">{{ name }}</span>{% endfor %}
    {% for name in item.missing %}<span class="badge text-bg-light border me-1">buy {{ name }}</span>{% endfor %}
  </div>
</div>
{% empty %}
<div class="alert alert-info">No recipe matches yet. Try more ingredients or a longer cooking time.</div>
{% endfor %}
<p class="text-secondary small mt-3">
  Hidden for you: {{ result.hidden.diet }} by diet, {{ result.hidden.allergy }} by allergy,
  {{ result.hidden.unknown }} that we could not check. Always read food labels.
</p>
''')
    o.nav("My kitchen", "find", "Find")
    o.replace("@T@home.html", '''href="{% url 'recipe_list' %}">Browse recipes''', '''href="{% url 'find' %}">Find a recipe''')


LESSON = K.lesson(
    title="Main logic: match food with recipes",
    goal="Compare the food at home with every recipe, hide unsafe recipes and show the best matches first.",
    outcomes=["Clean the words a user types", "Use a hard filter for diet and allergies", "Calculate and sort by a match percentage"],
    analogy="You open the fridge and then the recipe book. First you skip every page you must not eat. Then you tick what you already have. The page with the most ticks wins.",
    concepts=[("Index", "A dictionary where every name points to one food: dahi, curd and yogurt."),
              ("Hard filter", "A rule that removes a recipe completely. A high score cannot bring it back."),
              ("Match score", "Food you have, divided by food the recipe needs, times 100.")],
    code=[("recipes/services/finder.py", "def main_names", 4, "One name for each food", ["The user may type dahi, the recipe may say yogurt.", "Both become yogurt before we compare."]),
          ("recipes/services/finder.py", "def reason_to_hide", 12, "Safety comes first", ["The strictest food decides the diet of the recipe.", "With an allergy, a recipe with an unknown food is hidden too."]),
          ("recipes/services/finder.py", "results.append", 6, "Score and missing food", ["`found` is need and have together.", "Salt, water and oil are not counted, because you always have them."])],
    run=RUN, open="http://127.0.0.1:8000/find/",
    build=["Write `services/finder.py` one function at a time.", "Create `FindForm` with ingredients and time.", "Write the `find` view and URL.", "Create `find.html` and `_result.html`.", "Test with `rice, onions, carrot, peas, dahi`."],
    expected=["`rice, onions, carrot, peas, dahi` gives Vegetable Pulao 67% first", "Green names are at home, `buy` names are missing", "The last line tells how many recipes are hidden and why"],
    mistakes=[("`onions` is not found", "Try the name without the last s. See `find_food`."),
              ("Every recipe gets a high score", "Remove staples from both sides before you compare."),
              ("`division by zero`", "Skip recipes with no matching food before you divide.")],
    task=["Split the typed text into clean ingredient names.", "Hide recipes that break the user's diet or allergies.", "Calculate the match percentage and the missing food.", "Sort by best match and show the list."],
    done=["dahi matches a recipe with yogurt", "With a dairy allergy, Paneer Bhurji is not in the results"],
    extra="Show only recipes that need at most two more ingredients.",
    quiz=[("A recipe needs 6 foods and you have 4. What is the score?", "67%"),
          ("Why is allergy a hard filter and not a lower score?", "Because a 90% match can still be dangerous for the user."),
          ("What does need - have give?", "The food you still have to buy.")])
