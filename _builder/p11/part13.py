from common import lesson

T = "captions/templates/captions/"

def code(o):
    V = "captions/views.py"
    o.write("captions/services/photo_facts.py", '''
"""Reads simple facts from a photo: colours, light and shape. No AI needed."""
import math
from collections import Counter

COLOURS = {
    "black": (25, 25, 30), "white": (245, 245, 245), "grey": (135, 135, 135),
    "red": (200, 45, 40), "orange": (245, 145, 50), "golden": (240, 200, 90),
    "green": (60, 130, 60), "blue": (45, 110, 190), "sky blue": (150, 205, 240),
    "purple": (110, 45, 95), "pink": (240, 150, 180), "brown": (110, 70, 45),
    "sand": (228, 205, 158),
}


def nearest_colour(pixel):
    return min(COLOURS, key=lambda name: math.dist(COLOURS[name], pixel))


def main_colours(photo):
    """Up to three colour names that cover at least 10% of the photo."""
    data = photo.resize((40, 40)).tobytes()
    votes = Counter(nearest_colour(data[i:i + 3]) for i in range(0, len(data), 3))
    return [name for name, count in votes.most_common(3) if count >= 160]


def light(photo):
    data = photo.convert("L").resize((40, 40)).tobytes()
    average = sum(data) / len(data)  # 0 is black, 255 is white
    if average < 90:
        return "dark"
    return "bright" if average > 165 else "soft"


def shape(photo):
    ratio = photo.width / photo.height
    if ratio > 1.15:
        return "wide"
    return "tall" if ratio < 0.87 else "square"


def read_photo(photo):
    return {"colours": main_colours(photo), "light": light(photo), "shape": shape(photo)}
''')
    o.write("captions/services/caption_maker.py", '''
"""Fills caption sentences with the facts of a photo."""

SENTENCES = {
    "happy": ["{title}. {colour} skies or not, today was a good day.",
              "Some days need no filter, only {light} light and a big smile.",
              "Saving this one for a bad day: {title}."],
    "calm": ["{title}. Slow down, breathe, look again.",
             "A little {colour}, a little quiet. That is enough for today.",
             "{Light} light, no hurry."],
    "funny": ["{title}. No, I will not explain.",
              "I came for the photo and stayed for the snacks.",
              "Plot twist: this took 47 tries. {title}."],
    "proud": ["{title}. It took time, and it was worth it.",
              "Small steps, long days, and now this.",
              "Remember this {light} moment. We earned it."],
}


def make_captions(title, mood, facts):
    colour = facts["colours"][0] if facts["colours"] else "colourful"
    values = {
        "title": title.strip().rstrip("."), "colour": colour,
        "light": facts["light"], "Light": facts["light"].capitalize(),
    }
    return [upper_first(sentence.format(**values)) for sentence in SENTENCES[mood]]


def upper_first(text):
    return text[:1].upper() + text[1:]


def make_hashtags(topic, mood, facts):
    tags = topic.hashtags.split()
    tags += [f"#{colour.replace(' ', '')}" for colour in facts["colours"][:2]]
    tags += [f"#{mood}", f"#{facts['light']}light"]
    return list(dict.fromkeys(tags))[:10]
''')
    o.replace("captions/services/caption_maker.py", '"{title}. {colour} skies or not, today was a good day."', '"{title}. Today was a good day, and here is the proof."')
    o.replace(V, "from .models import Post\n", "from .models import Post\nfrom .services.caption_maker import make_captions, make_hashtags\nfrom .services.photo_facts import read_photo\nfrom .services.photos import open_photo\n")
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.views.decorators.http import require_POST\n")
    o.append(V, '''

@login_required
@require_POST
def post_suggest(request, pk):
    post = get_object_or_404(Post, pk=pk, owner=request.user)
    if not post.photo:
        messages.error(request, "Add a photo first.")
        return redirect("post_update", pk=post.pk)
    with post.photo.open("rb") as file:
        facts = read_photo(open_photo(file))
    result = {
        "facts": facts,
        "captions": make_captions(post.title, post.mood, facts),
        "hashtags": make_hashtags(post.topic, post.mood, facts),
    }
    return render(request, "captions/suggestion.html", {"post": post, "result": result})
''')
    o.replace("captions/urls.py", '''name="post_photo"),
''', '''name="post_photo"),
    path("posts/<int:pk>/suggest/", views.post_suggest, name="post_suggest"),
''')
    o.write(T + "_facts.html", '''
<div class="card card-body mt-3">
  <h2 class="h6">What the app read from the photo</h2>
  <p class="mb-1">
    {% for colour in result.facts.colours %}<span class="badge text-bg-light border me-1">{{ colour }}</span>{% endfor %}
  </p>
  <p class="small mb-0">Light: {{ result.facts.light }} | Shape: {{ result.facts.shape }}
    {% if result.facts.shape == "tall" %}(good for a story or status){% elif result.facts.shape == "wide" %}(good for a cover or a group photo){% endif %}</p>
</div>
''')
    o.append("captions/static/captions/style.css", ".col-md-5 .post-photo { height: auto; max-height: 460px; object-fit: contain; background: #e2e8f0; }\n")
    o.write(T + "suggestion.html", '''
{% extends "captions/base.html" %}

{% block title %}Captions | Caption Maker{% endblock %}

{% block content %}
<a href="{% url 'post_detail' post.pk %}">Back to the post</a>
<h1 class="h3 mt-3">Captions for "{{ post.title }}"</h1>
<div class="row g-4">
  <div class="col-md-5">
    <div class="rounded overflow-hidden">{% include "captions/_photo.html" %}</div>
    {% include "captions/_facts.html" %}
  </div>
  <div class="col-md-7">
    {% for caption in result.captions %}
    <div class="card card-body mb-3">
      <p class="lead mb-0 caption">{{ caption }}</p>
    </div>
    {% endfor %}
    <div class="card card-body">
      <h2 class="h6">Hashtags</h2>
      <p class="hashtags mb-0">{{ result.hashtags|join:" " }}</p>
    </div>
  </div>
</div>
{% endblock %}
''')
    o.replace(T + "post_detail.html", '''    <a class="btn btn-outline-secondary btn-sm"''', '''    {% if post.photo %}
    <form method="post" action="{% url 'post_suggest' post.pk %}" class="mb-3">
      {% csrf_token %}
      <button class="btn btn-brand" type="submit">Suggest captions</button>
    </form>
    {% endif %}
    <a class="btn btn-outline-secondary btn-sm"''')

LESSON = lesson(
    title="Main logic: from photo to caption",
    goal="Read colours, light and shape from the photo and use them to fill caption sentences and hashtags.",
    outcomes=["Find the main colours of a photo", "Measure how bright a photo is", "Fill sentences with values"],
    analogy="Remember the fill-in-the-blanks questions in school. We have ready sentences with empty places, and the photo tells us which words to write there.",
    concepts=[("Average light", "0 is black and 255 is white. The average tells us if the photo is dark, soft or bright."),
              ("Nearest colour", "Every pixel votes for the closest name in our colour list."),
              ("Text template", "A sentence with places such as `{title}` that Python fills in.")],
    code=[("captions/services/photo_facts.py", "def nearest_colour", 9, "Pixels vote for a colour", ["`math.dist` is the distance between two colours.", "1,600 pixels vote. A colour needs 160 votes, which is 10%."]),
          ("captions/services/photo_facts.py", "def light", 6, "Dark, soft or bright", ["`convert(\"L\")` makes the photo grey.", "Below 90 is dark and above 165 is bright."]),
          ("captions/services/caption_maker.py", "def make_hashtags", 5, "Hashtags from topic and photo", ["First the tags of the topic, then colour, mood and light.", "`dict.fromkeys` removes repeats and `[:10]` keeps ten at most."])],
    open="http://127.0.0.1:8000/posts/",
    build=["Write `services/photo_facts.py` and test it with `samples/sunset.jpg` in the shell.", "Write the sentences in `services/caption_maker.py`.", "Add `make_captions` and `make_hashtags`.", "Write the `post_suggest` view and URL.", "Create `suggestion.html`."],
    expected=["The beach photo is tall and has blue in its colours", "Three captions fit the chosen mood", "The hashtags include the topic and a colour"],
    mistakes=[("`KeyError: 'title'`", "Every name in the sentence needs a value in `values`."),
              ("The colour names look wrong", "Add more colours to `COLOURS` or change their numbers."),
              ("`405 Method Not Allowed`", "The page starts with a POST form, not with a link.")],
    task=["Write a function that finds the three main colours.", "Write a function that says dark, soft or bright.", "Make three captions for each mood.", "Make hashtags from the topic, mood and photo."],
    done=["Different moods give different captions", "No hashtag appears twice"],
    extra="Add a new mood called thankful with three sentences of your own.",
    quiz=[("What does an average light of 250 mean?", "The photo is almost white, so it is bright."),
          ("Does this code know what is in the photo?", "No. It knows only colours, light and shape. The topic comes from the user."),
          ("Why do we make the photo small first?", "Counting 1,600 pixels is much faster than counting millions.")])
