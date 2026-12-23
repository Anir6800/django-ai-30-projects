from common import AI_HEAD, ASK_TEXT, KEY_STEPS, M14, PRIVACY_STEP, RUN, env
from text import K


def code(o):
    o = K.ops(o)
    V = "notebook/views.py"
    env(o)
    o.write("notebook/services/ideas.py", '''
"""One more meal idea for the week, from Gemini or from the user's own notebook."""
import logging

''' + AI_HEAD.replace("from django.conf import settings\n", "from django.conf import settings\n\nfrom .shopping import word_key\n") + '''

def get_idea(names, recipes):
    """Returns (idea text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(names)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_idea(names, recipes), "demo"


def build_prompt(names):
    # Only food names are sent. Dates, people and recipes stay on our server.
    return (
        "You help an Indian family plan simple home meals.\\n"
        f"They already buy: {', '.join(names)}\\n"
        "Suggest one more dish that uses mostly these foods. "
        "Give the name, the extra foods to buy and 4 short steps. "
        "Use simple English, under 120 words, plain text without Markdown."
    )
''' + ASK_TEXT + '''

def demo_idea(names, recipes):
    """Finds the recipe in the notebook that shares the most food with the list."""
    have = {word_key(name) for name in names}
    best, best_share, best_foods = None, 0, []
    for recipe in recipes:
        foods = [item.name for item in recipe.ingredients.all()]
        shared = [name for name in foods if word_key(name) in have]
        if foods and len(shared) / len(foods) > best_share:
            best, best_share, best_foods = recipe, len(shared) / len(foods), foods
    if not best:
        return "No other recipe in your notebook uses these foods. Add more recipes."
    extra = [name for name in best_foods if word_key(name) not in have]
    return (
        f"Try {best.title} from your notebook. You already buy {len(best_foods) - len(extra)} "
        f"of its {len(best_foods)} ingredients.\\n"
        f"Also buy: {', '.join(extra) or 'nothing'}."
    )
''')
    o.replace(V, "from .services.plan import week_plan, week_start\n", "from .services.ideas import get_idea\nfrom .services.plan import week_plan, week_start\n")
    o.append(V, '''

@login_required
@require_POST
def plan_idea(request):
    start = week_start(request.POST.get("week", ""))
    plan = week_plan(request.user, start)
    if not plan["items"]:
        messages.warning(request, "Plan a meal with ingredients first.")
        return redirect_to_week(start)
    planned = [meal.recipe_id for day, meals in plan["days"] for meal in meals]
    others = Recipe.objects.visible_to(request.user).exclude(pk__in=planned)
    names = [item["name"] for item in plan["items"]]
    idea, source = get_idea(names, others.prefetch_related("ingredients"))
    form = PlanForm(user=request.user, initial={"date": first_day(start)})
    context = {"form": form, "plan": plan, "idea": idea, "idea_source": source}
    return render(request, "notebook/plan.html", context)
''')
    o.urls("plan", 'path("plan/idea/", views.plan_idea, name="plan_idea")')
    o.replace("@T@plan.html", '''    <form method="post" class="card card-body">
''', '''    <form method="post" action="{% url 'plan' %}" class="card card-body">
''')
    o.replace("@T@plan.html", '''  <div class="col-lg-5">
''', '''  <div class="col-lg-5">
    {% if plan.items %}
    <div class="card card-body mb-3">
      <h2 class="h5">One more meal?</h2>
      {% if idea %}
      <div><span class="badge text-bg-light border mb-2">
        {% if idea_source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}</span></div>
      {{ idea|linebreaks }}
      <p class="small text-secondary">Check the ingredients yourself if someone has a food allergy.</p>
      {% endif %}
      <form method="post" action="{% url 'plan_idea' %}">
        {% csrf_token %}
        <input type="hidden" name="week" value="{{ plan.start|date:'Y-m-d' }}">
        <button class="btn btn-outline-secondary btn-sm" type="submit">Suggest a meal from this food</button>
      </form>
    </div>
    {% endif %}
''')


LESSON = K.lesson(
    title="Connect the Gemini AI",
    goal="Suggest one more meal that uses the food you already buy, with Gemini or with your own notebook.",
    outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Handle errors with a fallback"],
    analogy="You show your vegetable bag to a neighbour and ask: what else can I cook with this? If the neighbour is not at home, you open your own notebook and look. That is our demo mode.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("notebook/services/ideas.py", "def get_idea", 9, "Try Gemini, then the notebook", ["No key means demo mode.", "Any network or answer problem also ends in demo mode."]),
          ("notebook/services/ideas.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."]),
          ("notebook/services/ideas.py", "def demo_idea", 9, "A real demo mode", ["For each recipe we count the foods that are already on the list.", "The recipe with the biggest share wins."])],
    run=RUN, open="http://127.0.0.1:8000/plan/",
    build=["Install `requests` and `python-dotenv`."] + KEY_STEPS + ["Load `.env` in settings.", "Write `services/ideas.py`.", "Add the `plan_idea` view and a button in `plan.html`.", PRIVACY_STEP],
    expected=["Without a key: a recipe from the notebook with a Demo mode badge", "With a key: a new dish with a Written by Gemini AI badge", "The page works even when the internet is off"],
    mistakes=M14,
    task=["Create a .env file and read it in settings.", "Ask Gemini for one more meal from the shopping list.", "Write a demo answer that searches the user's own recipes.", "Show on the page which one was used."],
    done=["The button works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Let the user type a wish, such as something quick, and add it to the prompt.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("What do we send to Gemini?", "Only the food names from the shopping list."),
          ("How does demo mode choose a dish?", "It takes the recipe that shares the biggest part of its food with the list.")])
