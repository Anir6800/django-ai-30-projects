from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    V, F = "outfits/views.py", "outfits/forms.py"
    o.write("outfits/services/stylist.py", '''
"""Builds outfits and gives each one a score. No AI needed."""
from itertools import product

# The biggest number of points for each part.
WARMTH_POINTS, RAIN_POINTS, OCCASION_POINTS, COLOUR_POINTS = 40, 25, 25, 10
CALM = {"black", "white", "grey", "brown", "cream"}
GOOD_PAIRS = [{"blue", "yellow"}, {"blue", "red"}, {"green", "yellow"}, {"blue", "pink"}]


def needed_warmth(feels):
    """How much warmth should all clothes have together?"""
    for degrees, warmth in [(32, 2), (26, 3), (20, 4), (14, 6), (8, 8)]:
        if feels >= degrees:
            return warmth
    return 11


def warmth_part(clothes, feels):
    # Shoes do not change much, so we do not count them.
    total = sum(item.warmth for item in clothes if item.kind != "shoes")
    gap = total - needed_warmth(feels)
    points = max(0, WARMTH_POINTS - 8 * abs(gap))
    if abs(gap) <= 1:
        return points, f"Right warmth for {feels} degrees"
    return points, f"A little too {'warm' if gap > 0 else 'light'} for {feels} degrees"


def rain_part(clothes, umbrella):
    points, safe = 0, [item for item in clothes if item.rain_safe]
    if umbrella or any(item.kind == "outer" for item in safe):
        points += 15
    if any(item.kind == "shoes" for item in safe):
        points += 10
    names = [item.name for item in safe] + ([umbrella.name] if umbrella else [])
    reason = f"Good in the rain: {', '.join(names)}" if names else "Not good for rain"
    return points, reason


def occasion_part(clothes, occasion):
    fits = sum(occasion in item.occasion_list() for item in clothes)
    points = OCCASION_POINTS * fits / len(clothes)
    return points, f"{fits} of {len(clothes)} items fit {occasion}"


def colour_part(clothes):
    bright = {item.colour for item in clothes} - CALM
    if len(bright) <= 1:
        return COLOUR_POINTS, "The colours go well together"
    if bright in GOOD_PAIRS:
        return COLOUR_POINTS, f"{' and '.join(sorted(bright)).capitalize()} go well together"
    return 0, f"Many bright colours: {', '.join(sorted(bright))}"


def score_outfit(clothes, umbrella, weather, occasion):
    parts = [warmth_part(clothes, weather["feels"]), occasion_part(clothes, occasion),
             colour_part(clothes)]
    possible = WARMTH_POINTS + OCCASION_POINTS + COLOUR_POINTS
    if weather["rain"] >= 50:  # rain counts only when it is likely
        parts.insert(1, rain_part(clothes, umbrella))
        possible += RAIN_POINTS
    score = round(100 * sum(points for points, _ in parts) / possible)
    return score, [reason for _, reason in parts]


def make_outfits(items, weather, occasion, limit=3):
    """Tries the possible outfits and returns the best ones."""
    groups = {}
    for item in sorted(items, key=lambda item: occasion not in item.occasion_list()):
        group = groups.setdefault(item.kind, [])
        if len(group) < 12:  # more items would make the search slow
            group.append(item)
    bodies = list(product(groups.get("top", []), groups.get("bottom", [])))
    bodies += [(item,) for item in groups.get("onepiece", [])]
    umbrella = None
    if weather["rain"] >= 50:
        umbrella = next((item for item in groups.get("accessory", []) if item.rain_safe), None)
    results = []
    outers = [None] + groups.get("outer", [])
    for body, outer, shoes in product(bodies, outers, groups.get("shoes", [])):
        clothes = [*body, *([outer] if outer else []), shoes]
        score, reasons = score_outfit(clothes, umbrella, weather, occasion)
        results.append((score, clothes, reasons))
    results.sort(key=lambda result: (-result[0], len(result[1])))
    return choose_different(results, umbrella, limit)


def choose_different(results, umbrella, limit):
    """Every outfit starts with another top or one-piece, so the user sees real choices."""
    outfits, used = [], set()
    for score, clothes, reasons in results:
        if len(outfits) < limit and clothes[0] not in used:
            used.add(clothes[0])
            items = [*clothes, *([umbrella] if umbrella else [])]
            outfits.append({
                "score": score, "reasons": reasons,
                "items": [{"id": i.pk, "name": i.name, "colour": i.colour} for i in items],
            })
    return outfits
''')
    o.append(F, '''

class OutfitForm(WeatherForm):
    occasion = forms.ChoiceField(choices=OCCASIONS)
    only_mine = forms.BooleanField(
        required=False, label="Use only my own clothes",
        help_text="Leave empty to use the sample wardrobe too.",
    )
''')
    o.replace(V, "import ItemForm, SignUpForm, WeatherForm\nfrom .models import ClothingItem\n", "import ItemForm, OutfitForm, SignUpForm, WeatherForm\nfrom .models import ClothingItem\nfrom .services.stylist import make_outfits\n")
    o.append(V, '''

@login_required
def wear(request):
    form = OutfitForm(request.POST or None)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        items = ClothingItem.objects.visible_to(request.user)
        if data["only_mine"]:
            items = items.filter(owner=request.user)
        now = sample_weather(data["city"])
        context["weather"] = now
        context["outfits"] = make_outfits(items, now, data["occasion"])
    return render(request, "outfits/wear.html", context)
''')
    o.urls("weather", 'path("wear/", views.wear, name="wear")')
    o.write("@T@wear.html", '''
{% extends "outfits/base.html" %}

{% block title %}What to wear | Weather Wardrobe{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">What to wear</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "outfits/_fields.html" %}
      <button class="btn btn-brand" type="submit">Show outfits</button>
    </form>
  </div>
  <div class="col-lg-8">
    {% if weather %}
      {% include "outfits/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose a city and an occasion. Your outfits will appear here.</p>
    {% endif %}
  </div>
</div>
{% endblock %}
''')
    o.write("@T@_result.html", '''
{% include "outfits/_weather.html" %}
{% for outfit in outfits %}
<div class="card card-body mb-2 py-2">
  <div class="d-flex justify-content-between align-items-center">
    <h2 class="h6 mb-0">Outfit {{ forloop.counter }}</h2>
    <strong class="score fs-5">{{ outfit.score }}%</strong>
  </div>
  <div class="d-flex flex-wrap gap-2 my-2">
    {% for item in outfit.items %}
    <a class="badge text-bg-light border text-decoration-none fs-6 fw-normal text-wrap text-start"
       href="{% url 'item_detail' item.id %}"><span class="dot dot-{{ item.colour }}"></span> {{ item.name }}</a>
    {% endfor %}
  </div>
  <ul class="small mb-0">{% for reason in outfit.reasons %}<li>{{ reason }}</li>{% endfor %}</ul>
</div>
{% empty %}
<div class="alert alert-info">Not enough clothes. You need shoes and a top with a bottom, or a one-piece.
  <a href="{% url 'item_create' %}">Add an item</a></div>
{% endfor %}
''')
    o.nav("Weather", "wear", "What to wear", only_users=True)
    o.replace("@T@home.html", '''href="{% url 'item_list' %}">Open the wardrobe''', '''href="{% url 'wear' %}">Show me outfits''')


LESSON = K.lesson(
    title="Main logic: build and score outfits",
    goal="Try every combination of clothes, give each outfit a score and show the best three.",
    outcomes=["Combine lists with product()", "Score warmth, rain, occasion and colour", "Show different and clear results"],
    analogy="Your mother looks at the sky, then at the cupboard. This shirt, those trousers, no jacket, take the umbrella. She tries outfits in her head and says the best one. Our program does the same.",
    concepts=[("Combination", "7 tops and 5 bottoms make 35 pairs. `product()` lists all of them."),
              ("Weight", "Warmth 40 points, rain 25, occasion 25 and colour 10."),
              ("Condition", "Rain points count only when the chance of rain is 50% or more.")],
    code=[("outfits/services/stylist.py", "def warmth_part", 8, "Warm, but not too warm", ["We add the warmth of the clothes and compare it with the needed number.", "Each step too much or too little costs 8 points."]),
          ("outfits/services/stylist.py", "def score_outfit", 9, "Add the parts", ["Every part gives points and one reason.", "On a dry day the rain part is left out."]),
          ("outfits/services/stylist.py", "    for body, outer, shoes", 4, "Try the outfits", ["`None` means no jacket.", "`*body` puts the top and bottom, or the one-piece, in the list."])],
    run=RUN, open="http://127.0.0.1:8000/wear/",
    build=["Write the four score parts in `services/stylist.py`.", "Add `make_outfits` and `choose_different`.", "Create `OutfitForm` from `WeatherForm`.", "Write the `wear` view and URL.", "Create `wear.html` and `_result.html`.", "Test: Mumbai and Office, then Shimla and College."],
    expected=["Mumbai and Office gives rain boots and an umbrella", "Shimla gives warm layers", "Every outfit shows its score and reasons"],
    mistakes=[("The page is very slow", "Too many combinations. Keep at most 12 items of each type."),
              ("All three outfits look the same", "Use each top only once. See `choose_different`."),
              ("`product` gives an empty list", "One list is empty, for example no shoes. Show a friendly message.")],
    task=["Make all possible outfits from the clothes.", "Give points for warmth, rain, occasion and colour.", "Write one reason for each part.", "Show the best three outfits."],
    done=["Jaipur never gives a winter coat as the first outfit", "Using only your own clothes without shoes shows a message"],
    extra="Add a scarf when it feels colder than 8 degrees.",
    quiz=[("How many pairs do 7 tops and 5 bottoms make?", "35, because 7 x 5 = 35."),
          ("Why is None in the list of jackets?", "So the program also tries outfits without a jacket."),
          ("When do rain points count?", "When the chance of rain is 50% or more.")])
