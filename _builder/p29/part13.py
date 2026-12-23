from common import lesson

T = "plantid/templates/plantid/"

def code(o):
    V = "plantid/views.py"
    o.write("plantid/services/leaf_colour.py", '''
"""Reads the colour of the leaf from the photo with Pillow. No AI needed."""


def read_colour(photo):
    """Returns dark, light or other. An empty text means: no clear leaf found."""
    data = photo.resize((100, 100)).convert("HSV").tobytes()
    pixels = [data[i:i + 3] for i in range(0, len(data), 3)]
    # The background is grey, so its colour is weak. Strong colours are the leaf.
    leaf = [(hue, light) for hue, strength, light in pixels if strength > 70 and light > 40]
    if len(leaf) < 1000:  # less than 10% of the photo
        return ""
    green = [light for hue, light in leaf if 45 <= hue <= 125]
    if len(green) < len(leaf) / 2:
        return "other"
    return "dark" if sum(green) / len(green) < 135 else "light"
''')
    o.write("plantid/services/identify.py", '''
"""Compares a leaf with every plant in the list and gives points. No AI needed."""

# Shape says the most about a plant. Colour says little, because light changes it.
POINTS = {"leaf_shape": 40, "leaf_edge": 20, "leaf_size": 20, "leaf_smell": 10, "leaf_colour": 10}
NAMES = {"leaf_shape": "shape", "leaf_edge": "edge", "leaf_size": "size",
         "leaf_smell": "smell", "leaf_colour": "colour"}


def compare(plant, answers):
    """Points for each answer that is the same as in our plant list."""
    same = [key for key in POINTS if answers[key] and answers[key] == getattr(plant, key)]
    return {
        "plant": plant,
        "score": sum(POINTS[key] for key in same),
        "reasons": ", ".join(NAMES[key] for key in same),
    }


def find_matches(answers, plants):
    """The three closest plants, best first."""
    results = [compare(plant, answers) for plant in plants]
    results.sort(key=lambda result: result["score"], reverse=True)
    return [result for result in results[:3] if result["score"] > 0]


def get_confidence(matches):
    """Good needs many points and a clear distance from the second plant."""
    best = matches[0]["score"] if matches else 0
    second = matches[1]["score"] if len(matches) > 1 else 0
    if best >= 80 and best - second >= 20:
        return "good"
    return "fair" if best >= 60 else "low"
''')
    o.replace(V, "from .models import LeafPhoto, Plant\n", "from .models import LeafPhoto, Plant\nfrom .services.identify import find_matches, get_confidence\nfrom .services.leaf_colour import read_colour\nfrom .services.photos import open_photo\n")
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.views.decorators.http import require_POST\n")
    o.append(V, '''

@login_required
@require_POST
def leaf_identify(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    with leaf.photo.open("rb") as file:
        colour = read_colour(open_photo(file))
    answers = {
        "leaf_shape": leaf.leaf_shape, "leaf_edge": leaf.leaf_edge,
        "leaf_size": leaf.leaf_size, "leaf_smell": leaf.leaf_smell, "leaf_colour": colour,
    }
    matches = find_matches(answers, Plant.objects.visible_to(request.user))
    result = {"leaf_colour": colour, "confidence": get_confidence(matches)}
    context = {"leaf": leaf, "result": result, "matches": matches}
    return render(request, "plantid/result.html", context)
''')
    o.replace("plantid/urls.py", '''name="leaf_photo"),
''', '''name="leaf_photo"),
    path("leaves/<int:pk>/identify/", views.leaf_identify, name="leaf_identify"),
''')
    o.write(T + "result.html", '''
{% extends "plantid/base.html" %}

{% block title %}Result | Leaf Finder{% endblock %}

{% block content %}
<a href="{% url 'leaf_detail' leaf.pk %}">Back to the leaf</a>
<h1 class="h3 mt-3">Closest plants for "{{ leaf }}"</h1>
<div class="row g-4">
  <div class="col-md-5">
    <img class="leaf-photo large rounded" src="{% url 'leaf_photo' leaf.pk %}" alt="{{ leaf }}">
    <p class="small text-secondary mt-2 mb-0">
      Leaf colour in the photo:
      {% if result.leaf_colour == "dark" %}dark green{% elif result.leaf_colour == "light" %}light green{% elif result.leaf_colour == "other" %}not green{% else %}not clear{% endif %}
    </p>
  </div>
  <div class="col-md-7">
    <p>
      <span class="badge {% if result.confidence == 'good' %}text-bg-success{% elif result.confidence == 'fair' %}text-bg-warning{% else %}text-bg-secondary{% endif %}">Confidence: {{ result.confidence }}</span>
      {% if result.confidence == "good" %}One plant is clearly ahead, but check the whole plant too.
      {% elif result.confidence == "fair" %}More than one plant is close. Read the differences.
      {% else %}Too few points. Answer more questions.{% endif %}
    </p>
    {% for match in matches %}
    <div class="card card-body mb-3">
      <div class="d-flex justify-content-between">
        <h2 class="h5 mb-1">{{ forloop.counter }}. {{ match.plant }}</h2>
        <strong class="text-nowrap">{{ match.score }} of 100</strong>
      </div>
      <div class="progress mb-2" style="height: 8px" role="progressbar" aria-label="Points"
           aria-valuenow="{{ match.score }}" aria-valuemin="0" aria-valuemax="100">
        <div class="progress-bar bar-brand" style="width: {{ match.score }}%"></div>
      </div>
      <div class="small text-secondary">Same: {{ match.reasons }}</div>
      <div class="mt-2">
        <a href="{% url 'plant_detail' match.plant.pk %}">Leaf and care tips</a>
      </div>
    </div>
    {% empty %}
    <p>No plant in our list is close. Please answer at least the question about the shape.</p>
    {% endfor %}
  </div>
</div>
{% include "plantid/_safety_note.html" %}
{% endblock %}
''')
    o.append("plantid/static/plantid/style.css", "\n.bar-brand { background: #4d7c0f; }\n")
    o.replace(T + "leaf_detail.html", '''      <a class="btn btn-outline-secondary btn-sm"''', '''      <form method="post" action="{% url 'leaf_identify' leaf.pk %}" class="mb-3">
        {% csrf_token %}
        <button class="btn btn-brand" type="submit">Find the plant</button>
      </form>
      <a class="btn btn-outline-secondary btn-sm"''')

LESSON = lesson(
    title="Main logic: points for each plant",
    goal="Compare the answers and the photo colour with every plant and show the three closest ones.",
    outcomes=["Read a leaf colour with Pillow", "Give points for equal facts", "Show an honest confidence"],
    analogy="It is like the game Guess Who. Each answer removes some faces. We do not remove plants, we give points, so one wrong answer does not spoil the game.",
    concepts=[("Score", "The sum of points for all facts that are the same. The maximum is 100."),
              ("Weight", "Important facts give more points. Shape gives 40, colour only 10."),
              ("Confidence", "How clear the winner is. It is good only when the second plant is far behind.")],
    code=[("plantid/services/identify.py", "    same = [", 6, "Points for one plant", ["`getattr(plant, key)` reads the field with that name.", "A Not sure answer is empty, so it gives no points."]),
          ("plantid/services/identify.py", "def find_matches", 5, "The three closest plants", ["Every plant gets a result.", "We sort by points and keep three."]),
          ("plantid/services/identify.py", "    best = ", 5, "How sure are we?", ["Two plants with 90 and 100 points are both possible, so the answer is only fair.", "Good needs a distance of 20 points."])],
    open="http://127.0.0.1:8000/leaves/",
    build=["Write `read_colour` in `services/leaf_colour.py`.", "Write `compare`, `find_matches` and `get_confidence` in `services/identify.py`.", "Write the `leaf_identify` view and URL.", "Create `result.html`.", "Test with the sample photos and correct answers."],
    expected=["`hibiscus_leaf.jpg` with oval, small teeth, 6 to 15 cm and no smell gives Hibiscus with 100 points", "The second plant has only 70 points, so confidence is good", "With only Not sure answers the confidence is low"],
    mistakes=[("`KeyError: 'leaf_colour'`", "The answers dictionary needs all five keys."),
              ("The wrong plant wins", "Check the leaf facts in the plant list and your own answers."),
              ("`405 Method Not Allowed`", "The search starts with a POST form, not with a link.")],
    task=["Read the leaf colour from the photo.", "Give points for each equal fact.", "Show the three best plants with points and reasons.", "Show if the confidence is good, fair or low."],
    done=["The four sample leaves put the right plant on top", "The reasons are visible for every plant"],
    extra="Change the points. When does the wrong plant win?",
    quiz=[("Why does shape give more points than colour?", "The shape stays the same, but light changes the colour in a photo."),
          ("What happens with a Not sure answer?", "It gives no points to any plant."),
          ("Can a plant with 100 points be wrong?", "Yes. A plant that is not in our list can have the same leaf facts.")])
