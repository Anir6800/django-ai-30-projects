from common import *


def code(o):
    o.replace(M, '''    text = models.TextField("your text")
''', '''    text = models.TextField("your text")
    tone = models.CharField(
        "tone you want", max_length=10, choices=TONES, default="formal")
''')
    o.replace(M, '''class DraftQuerySet(''', '''TONES = [
    ("formal", "Formal (teacher, office)"),
    ("friendly", "Friendly (friend, classmate)"),
    ("simple", "Simple (short, easy words)"),
]


class DraftQuerySet(''')
    o.run("manage.py", "makemigrations", APP, "-n", "draft_tone")
    o.write("writer/services/__init__.py", "")
    o.write("writer/services/counter.py", '''
"""Counts words and sentences and guesses the reading time."""
import re

WORDS_PER_MINUTE = 200


def count_text(text):
    words = re.findall(r"[\\w'-]+", text)
    sentences = [part for part in re.split(r"[.!?]+", text) if part.strip()]
    average = round(len(words) / len(sentences)) if sentences else 0
    return {
        "words": len(words),
        "sentences": len(sentences),
        "average": average,
        "seconds": round(len(words) / WORDS_PER_MINUTE * 60),
        "long_sentences": average > 20,
    }
''')
    o.replace(F, "from .models import Draft\n", "from .models import Draft\n\nMAX_CHARS = 3000\n")
    o.replace(F, '''fields = ["title", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 8})}''', '''fields = ["title", "tone", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 8, "maxlength": MAX_CHARS})}''')
    o.replace(F, '''            raise forms.ValidationError("Please write at least 3 words.")
''', '''            raise forms.ValidationError("Please write at least 3 words.")
        if len(text) > MAX_CHARS:
            raise forms.ValidationError(f"Please keep the text under {MAX_CHARS} characters.")
''')
    o.write(T + "draft_form.html", '''
{% extends "writer/form.html" %}
{% load static %}

{% block content %}
{{ block.super }}
<div class="row justify-content-center mt-3">
  <div class="col-lg-8">
    <p class="card card-body mb-0" id="live-count" aria-live="polite">Start typing to see the count.</p>
  </div>
</div>
{% endblock %}

{% block scripts %}<script src="{% static 'writer/counter.js' %}"></script>{% endblock %}
''')
    o.write("writer/static/writer/counter.js", '''
const box = document.getElementById("id_text");
const live = document.getElementById("live-count");

function showCount() {
  const words = (box.value.match(/[\\w'-]+/g) || []).length;
  const sentences = box.value.split(/[.!?]+/).filter((part) => part.trim()).length;
  const left = box.maxLength - box.value.length;
  live.textContent = `${words} words | ${sentences} sentences | ${left} characters left`;
}

box.addEventListener("input", showCount);
showCount();
''')
    for h in ("Add a draft", "Edit draft"):
        o.replace(V, f'''    context = {{"form": form, "heading": "{h}"}}
    return render(request, "writer/form.html", context)''', f'''    context = {{"form": form, "heading": "{h}"}}
    return render(request, "writer/draft_form.html", context)''')
    o.replace(V, "import Draft\n", "import Draft\nfrom .services.counter import count_text\n")
    o.replace(V, '''    return render(request, "writer/draft_detail.html", {"draft": draft})
''', '''    context = {"draft": draft, "count": count_text(draft.text)}
    return render(request, "writer/draft_detail.html", context)
''')
    o.replace(T + "draft_detail.html", '''    <p class="text-secondary">Added''', '''    <p class="text-secondary">Tone: {{ draft.get_tone_display }} | Added''')
    o.replace(T + "draft_detail.html", '''    {{ draft.text|linebreaks }}
''', '''    {{ draft.text|linebreaks }}
    <p class="bg-light rounded p-3">
      {{ count.words }} words | {{ count.sentences }} sentence{{ count.sentences|pluralize }} | about {{ count.seconds }} seconds to read
      {% if count.long_sentences %}<br>Tip: your sentences are long. Try to stay under 20 words.{% endif %}
    </p>
''')
    o.replace(T + "draft_list.html", '''        <h2 class="h5 mb-1">{{ draft.title }}</h2>
''', '''        <h2 class="h5 mb-1">{{ draft.title }}</h2>
        <p class="text-secondary mb-2">{{ draft.get_tone_display }}</p>
''')
    # The samples also need a fitting tone.
    text = (o.root / SEED).read_text()
    for title, tone in [("Leave request to a teacher", "formal"), ("Internship email", "formal"), ("Hostel complaint", "formal"),
                        ("Project report paragraph", "simple"), ("Invitation to a friend", "friendly"), ("Thank you note", "friendly")]:
        o.replace(SEED, f'    ("{title}",\n', f'    ("{title}", "{tone}",\n')
    o.replace(SEED, "# (title, text)", "# (title, tone, text)")
    o.replace(SEED, "for title, text in DRAFTS:", "for title, tone, text in DRAFTS:")
    o.replace(SEED, '            Draft.objects.get_or_create(title=title, owner=None, defaults={"text": text})', '''            values = {"text": text, "tone": tone}
            Draft.objects.get_or_create(title=title, owner=None, defaults=values)''')


LESSON = dict(
    title="A writing editor with live counts",
    goal="Let the user choose a tone and show a live count of words, sentences and characters left.",
    outcomes=["Add a choice field to an existing model", "Update a page live with JavaScript", "Count words and sentences with regex"],
    analogy="A taxi meter shows the fare while the car is moving. You do not wait until the end of the ride. Our counter also changes while you type.",
    concepts=[("Choices", "A fixed list of allowed values. The form shows them as a dropdown."),
              ("input event", "JavaScript runs our function after every key press."),
              ("Regular expression", "A pattern for searching text, such as `find every word`.")],
    code=[("writer/services/counter.py", "def count_text", 11, "Count in Python", ["The first pattern finds words.", "Splitting at `. ! ?` gives the sentences.", "The reading time uses 200 words for one minute."]),
          ("writer/static/writer/counter.js", "function showCount", 9, "Count while typing", ["The same idea in JavaScript.", "`textContent` shows text only, so it is safe."]),
          (M, "tone = models", 2, "A new field", ["`default` fills the old rows.", "Only the three tones in the list are allowed."])],
    run=RUN, open=URL + "drafts/add/",
    build=["Add `TONES` and the `tone` field, then migrate.", "Write `services/counter.py`.", "Add the tone and the length limit to `DraftForm`.", "Create `draft_form.html` and `counter.js`.", "Show the count on the detail page."],
    expected=["The numbers change while you type", "The form has a tone dropdown", "The detail page shows the words and the reading time"],
    mistakes=[("The count does not change", "Check that `counter.js` is loaded after the form."),
              ("`no such column: writer_draft.tone`", "Run `makemigrations` and `migrate`."),
              ("The dropdown shows no tone", "Pass `choices=TONES` to the field.")],
    task=["Add a tone field with three choices.", "Show the number of words and sentences while typing.", "Refuse texts above 3000 characters on the server.", "Show the reading time on the detail page."],
    done=["The live count and the detail page show the same number of words", "A very long text is refused with a clear message"],
    extra="Turn the live count red when fewer than 100 characters are left.",
    quiz=[("Why do we check the length again on the server?", "A user can remove the limit in the browser."),
          ("When does an input event happen?", "Every time the text in the box changes."),
          ("Why does a new field need a default?", "Old rows need a value too.")])
code, LESSON = part(code, LESSON)
