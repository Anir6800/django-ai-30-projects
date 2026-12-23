from common import AI_HEAD, ASK_JSON, KEY_STEPS, M14, PRIVACY_STEP, RUN, env
from text import K


def code(o):
    o = K.ops(o)
    V = "recipes/views.py"
    env(o)
    o.write("recipes/services/ideas.py", '''
"""A new recipe idea from Gemini, with a demo mode that needs no key."""
import json
import logging
import re

''' + AI_HEAD + '''SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "minutes": {"type": "integer"},
        "ingredients": {"type": "array", "items": {"type": "string"}},
        "steps": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "minutes", "ingredients", "steps"],
}


def get_idea(names, profile, index):
    """Returns (idea, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            idea = ask_gemini(build_prompt(names, profile))
            return check_idea(idea, profile, index), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_idea(names, profile, index), "demo"


def build_prompt(names, profile):
    return (
        "You are a careful home cook in India. Suggest one simple recipe.\\n"
        f"Food at home: {', '.join(names)}\\n"
        f"Diet: {profile.get_diet_display()}\\n"
        f"Never use these allergens: {', '.join(profile.allergies) or 'none'}\\n"
        "Use at most 8 ingredients and 6 short steps in simple English. "
        "Meat, fish and eggs must be fully cooked."
    )


def check_idea(idea, profile, index):
    """AI can make mistakes, so our own rules check the answer again."""
    if not isinstance(idea, dict) or not isinstance(idea.get("minutes"), int):
        raise ValueError("The answer has a wrong format")
    lists = [idea.get("ingredients"), idea.get("steps")]
    texts = [idea.get("title")] + [x for part in lists if isinstance(part, list) for x in part]
    if not all(lists) or not all(isinstance(x, str) and x.strip() for x in texts):
        raise ValueError("The answer has a wrong format")
    if unsafe_foods(" ".join(texts), profile, index):
        raise ValueError("The idea does not fit the diet or allergies")
    return {key: idea[key] for key in SCHEMA["required"]}


def is_allowed(food, profile):
    allergens = split_names(food.allergens)
    return LEVEL[food.diet] <= LEVEL[profile.diet] and not set(allergens) & set(profile.allergies)


def unsafe_foods(text, profile, index):
    """Known foods in the text that this user must not eat."""
    return [name for name, food in index.items() if not is_allowed(food, profile)
            and re.search(rf"(?<![a-z]){re.escape(name)}(s|es)?(?![a-z])", text.lower())]
''' + ASK_JSON + '''

def demo_idea(names, profile, index):
    """Fills a fixed text pattern. It is not a tested recipe, and the page says so."""
    foods = [food for food in (find_food(name, index) for name in names) if food]
    foods = [food for food in {f.name: f for f in foods}.values() if is_allowed(food, profile)]
    main = [food.name for food in foods if food.category in ("vegetable", "protein")][:3]
    grain = next((food.name for food in foods if food.category == "grain"), "")
    if not main:
        return {"title": "Add a vegetable or protein to get an idea", "minutes": 0,
                "ingredients": [], "steps": []}
    together = " and ".join([", ".join(main[:-1]), main[-1]] if len(main) > 1 else main)
    steps = [
        f"Wash and cut the {together}.",
        "If you use dal or beans, boil them first until soft.",
        f"Cook the {together} in a little oil until everything is fully cooked.",
        "Add salt and spices that you can eat safely.",
    ]
    if grain:
        steps.append(f"Cook the {grain} separately and serve together.")
    return {"title": f"Simple {together} pan", "minutes": 25,
            "ingredients": main + ([grain] if grain else []) + ["oil", "salt"], "steps": steps}
''')
    o.replace("recipes/services/ideas.py", "from django.conf import settings\n", "from django.conf import settings\n\nfrom .finder import LEVEL, find_food, split_names\n")
    o.replace(V, "from .services.finder import find_recipes\n", "from .services.finder import build_index, find_recipes, split_names\nfrom .services.ideas import get_idea\n")
    o.replace(V, '''        context["result"] = find_recipes(
            data["ingredients"], profile, recipes, Ingredient.objects.all(), data["max_minutes"]
        )
''', '''        foods = Ingredient.objects.all()
        result = find_recipes(data["ingredients"], profile, recipes, foods, data["max_minutes"])
        names = split_names(data["ingredients"])
        idea, source = get_idea(names, profile, build_index(foods))
        context["result"] = {**result, "idea": idea, "idea_source": source}
''')
    o.append("@T@_result.html", '''<div class="card card-body mt-3">
  <h2 class="h6">
    New idea: {{ result.idea.title }}
    <span class="badge text-bg-light border">
      {% if result.idea_source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span>
  </h2>
  {% if result.idea.steps %}
  <p class="mb-2">About {{ result.idea.minutes }} minutes. Uses: {{ result.idea.ingredients|join:", " }}</p>
  <ol>{% for step in result.idea.steps %}<li>{{ step }}</li>{% endfor %}</ol>
  {% endif %}
  <p class="small text-danger mb-0">
    {% if result.idea_source == "gemini" %}AI can make mistakes.{% else %}This is a fixed text pattern, not a tested recipe.{% endif %}
    Check every ingredient yourself if you have a food allergy.
  </p>
</div>
''')


LESSON = K.lesson(
    title="Connect the Gemini AI",
    goal="Ask Gemini for a new recipe idea, check it with our own rules, and use a demo idea when there is no key.",
    outcomes=["Keep an API key secret in .env", "Ask an AI for a JSON answer", "Never trust an AI answer without checking it"],
    analogy="Gemini is a creative guest cook. He has good ideas, but he may forget the allergy. So the head cook, our own Python code, reads his recipe before it reaches the table.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("JSON schema", "A form that the AI must fill: title, minutes, ingredients, steps."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("recipes/services/ideas.py", "def get_idea", 10, "Try Gemini, then demo", ["No key means demo mode.", "A network error, a wrong format or an unsafe food also ends in demo mode."]),
          ("recipes/services/ideas.py", "def ask_gemini", 15, "The API call", ["The key goes in a header, not in the address.", "`response_format` asks for JSON in the shape of our schema."]),
          ("recipes/services/ideas.py", "def unsafe_foods", 4, "Check the AI again", ["We look for every forbidden food in the title, ingredients and steps.", "If one is found, the idea is not shown."])],
    run=RUN, open="http://127.0.0.1:8000/find/",
    build=["Install `requests` and `python-dotenv`."] + KEY_STEPS + ["Load `.env` in settings.", "Write `services/ideas.py`.", "Show the idea and an allergy warning in `_result.html`.", PRIVACY_STEP],
    expected=["Without a key: a simple idea with a Demo mode badge", "With a key: a new recipe with a Written by Gemini AI badge", "The page works even when the internet is off"],
    mistakes=M14,
    task=["Create a .env file and read it in settings.", "Ask Gemini for one recipe as JSON.", "Check the answer against the diet and allergies.", "Write a demo idea and show which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "An idea with a forbidden food is never shown"],
    extra="Add a Save button that copies the idea into the user's own recipes.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Why do we check the AI answer again?", "AI can forget a rule, and a wrong allergen can hurt a person."),
          ("What happens when the internet is off?", "The app shows a demo idea and says Demo mode.")])
