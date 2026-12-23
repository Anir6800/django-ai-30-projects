from common import lesson

T = "plantcare/templates/plantcare/"

def code(o):
    V = "plantcare/views.py"
    o.write("plantcare/services/leaf_colours.py", '''
"""Measures the colours of a leaf and looks for signs of disease. No AI needed."""

# How much of the leaf (in %) must have this colour before we call it a sign.
LIMITS = {"brown": 8, "yellow": 20, "white": 12}


def pixel_colour(hue, strength, light):
    """Names one pixel. Pillow gives all three numbers from 0 to 255."""
    if strength < 45:
        return "white" if light > 175 else "other"  # grey, black or shadow
    if hue < 27 or hue > 240:
        return "brown" if light < 190 else "other"
    if hue < 45:
        return "yellow" if light > 110 else "brown"
    return "green" if hue < 125 else "other"


def colour_shares(photo):
    """Share of each leaf colour in %, or None when no leaf is visible."""
    w, h = photo.size
    middle = photo.crop((w // 5, h // 5, w * 4 // 5, h * 4 // 5))  # skip the background
    data = middle.resize((100, 100)).convert("HSV").tobytes()
    counts = {"green": 0, "yellow": 0, "brown": 0, "white": 0, "other": 0}
    for i in range(0, len(data), 3):
        counts[pixel_colour(*data[i:i + 3])] += 1
    total = 10_000 - counts.pop("other")
    if total < 4_000 or counts["white"] > 0.9 * total:
        return None
    return {name: round(100 * count / total) for name, count in counts.items()}


def check_leaf(photo):
    shares = colour_shares(photo)
    if shares is None:
        return {"sign": "unclear", "confidence": "none", "shares": {}}
    # 1.0 means exactly at the limit. The strongest sign wins.
    strength = {sign: shares[sign] / limit for sign, limit in LIMITS.items()}
    sign = max(strength, key=strength.get)
    if strength[sign] < 1:
        return {"sign": "none", "confidence": "low", "shares": shares}
    # We never say "high", because many problems can have the same colour.
    confidence = "medium" if strength[sign] >= 2 else "low"
    return {"sign": sign, "confidence": confidence, "shares": shares}
''')
    o.replace(V, "from .models import Disease, LeafPhoto\n", "from .models import Disease, LeafPhoto\nfrom .services.leaf_colours import check_leaf\nfrom .services.photos import open_photo\n")
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.views.decorators.http import require_POST\n")
    o.append(V, '''

@login_required
@require_POST
def leaf_check(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    with leaf.photo.open("rb") as file:
        result = check_leaf(open_photo(file))
    diseases = Disease.objects.visible_to(request.user).filter(
        crop=leaf.crop, main_sign=result["sign"]
    )
    context = {"leaf": leaf, "result": result, "diseases": diseases}
    return render(request, "plantcare/result.html", context)
''')
    o.replace("plantcare/urls.py", '''name="leaf_photo"),
''', '''name="leaf_photo"),
    path("leaves/<int:pk>/check/", views.leaf_check, name="leaf_check"),
''')
    o.write(T + "_result.html", '''
<div class="row g-3">
  <div class="col-md-5">
    <img class="leaf-photo large rounded" src="{% url 'leaf_photo' leaf.pk %}" alt="Photo of a {{ leaf.crop }} leaf">
  </div>
  <div class="col-md-7">
    <div class="card card-body h-100">
      <div class="d-flex justify-content-between">
        <h2 class="h5 result-sign">
          {% if result.sign == "brown" %}Brown areas found
          {% elif result.sign == "yellow" %}Yellow areas found
          {% elif result.sign == "white" %}White areas found
          {% elif result.sign == "none" %}No clear colour sign found
          {% else %}The leaf is not clear in this photo{% endif %}
        </h2>
        {% if result.sign != "unclear" %}
        <span class="badge text-bg-light border align-self-start">Confidence: {{ result.confidence }}</span>
        {% endif %}
      </div>
      {% for name, share in result.shares.items %}
      <div class="small">{{ name|capfirst }}: {{ share }}%</div>
      <div class="progress mb-2" style="height: 10px" role="progressbar" aria-label="{{ name }}"
           aria-valuenow="{{ share }}" aria-valuemin="0" aria-valuemax="100">
        <div class="progress-bar colour-{{ name }}" style="width: {{ share }}%"></div>
      </div>
      {% empty %}
      <p>Please take a new photo. One leaf should fill most of it, on a grey or dark surface.</p>
      {% endfor %}
      {% if result.sign == "none" %}
      <p class="small mb-0">This does not prove that the plant is healthy. Some diseases do not change the leaf colour.</p>
      {% elif result.sign == "yellow" %}
      <p class="small mb-0">Yellow leaves can also come from too much water, too little water or missing nutrients.</p>
      {% endif %}
    </div>
  </div>
</div>
''')
    o.write(T + "_diseases.html", '''
{% if diseases %}
<h2 class="h5 mt-4">Possible for {{ leaf.crop }}, not certain</h2>
<div class="row g-3">
  {% for disease in diseases %}
  <div class="col-md-6">
    <div class="card card-body h-100">
      <h3 class="h6">{{ disease.name }}</h3>
      <p class="mb-1">{{ disease.signs }}</p>
      <a href="{% url 'disease_detail' disease.pk %}">Signs and first steps</a>
    </div>
  </div>
  {% endfor %}
</div>
{% elif result.sign != "none" and result.sign != "unclear" %}
<p class="mt-3">Our list has no {{ leaf.crop }} disease with this main sign.</p>
{% endif %}
''')
    o.write(T + "result.html", '''
{% extends "plantcare/base.html" %}

{% block title %}Result | Plant Doctor{% endblock %}

{% block content %}
<a href="{% url 'leaf_detail' leaf.pk %}">Back to the photo</a>
<h1 class="h3 mt-3">Result for {{ leaf }}</h1>
{% include "plantcare/_result.html" %}
{% include "plantcare/_diseases.html" %}
{% include "plantcare/_expert_note.html" %}
{% endblock %}
''')
    o.append("plantcare/static/plantcare/style.css", '''
.colour-green { background: #15803d; }
.colour-yellow { background: #eab308; }
.colour-brown { background: #78350f; }
.colour-white { background: #94a3b8; }
''')
    o.replace(T + "leaf_detail.html", '''      <a class="btn btn-outline-danger''', '''      <form method="post" action="{% url 'leaf_check' leaf.pk %}" class="mb-3">
        {% csrf_token %}
        <button class="btn btn-brand" type="submit">Check this leaf</button>
      </form>
      <a class="btn btn-outline-danger''')

LESSON = lesson(
    title="Main logic: read the leaf colours",
    goal="Measure how green, yellow, brown and white the leaf is, and list diseases with the same sign.",
    outcomes=["Read the pixels of a photo", "Change colours into names", "Show an honest confidence"],
    analogy="A farmer first looks at the leaf from far away: is it green, yellow, brown or powdery? Our app does the same first look. It does not replace the expert who studies the plant.",
    concepts=[("Pixel", "One tiny dot of a photo. We use a small copy with 10,000 dots."),
              ("HSV", "Three numbers for a colour: which colour, how strong and how light."),
              ("Confidence", "How sure the app is. Ours says only low or medium, never high.")],
    code=[("plantcare/services/leaf_colours.py", "def pixel_colour", 9, "Give each pixel a name", ["Weak colours are white, grey or black.", "`hue` is the kind of colour: small is red or brown, then yellow, then green.", "Dark yellow counts as brown."]),
          ("plantcare/services/leaf_colours.py", "data = middle", 6, "Count the colours", ["We make the middle of the photo small, so counting is fast.", "Every 3 numbers are one pixel."]),
          ("plantcare/services/leaf_colours.py", "    strength = {", 7, "Choose the strongest sign", ["8% brown, 20% yellow or 12% white is the limit.", "Below every limit, the answer is no clear sign.", "Double the limit gives medium confidence."])],
    open="http://127.0.0.1:8000/leaves/",
    build=["Write `pixel_colour` in `services/leaf_colours.py`.", "Count the colours in `colour_shares`.", "Choose the sign in `check_leaf`.", "Write the `leaf_check` view and URL.", "Create `_result.html`, `_diseases.html` and `result.html`.", "Test with all four sample photos."],
    expected=["`brown_spots_leaf.jpg` with crop Tomato shows Brown areas found", "Early blight is listed as possible, not certain", "`healthy_leaf.jpg` shows No clear colour sign found"],
    mistakes=[("The background is counted too", "Use only the middle of the photo and let the leaf fill it."),
              ("Every leaf looks yellow", "The light may be yellow. Take the photo in daylight."),
              ("`405 Method Not Allowed`", "The check starts with a POST form, not with a link.")],
    task=["Write a function that names the colour of one pixel.", "Calculate the share of green, yellow, brown and white.", "Choose the strongest sign using limits.", "Show the possible diseases for that crop and sign.", "Say clearly that the result is not certain."],
    done=["The four sample photos give four different results", "The word possible is used on the result page"],
    extra="Change the limits and test again. When does a healthy leaf get a wrong result?",
    quiz=[("Why do we use only the middle of the photo?", "The edges often show the background and not the leaf."),
          ("Why does the app never say high confidence?", "Many problems have the same colour, so colour alone cannot be sure."),
          ("What can a yellow leaf mean apart from disease?", "Too much or too little water, or missing nutrients.")])
