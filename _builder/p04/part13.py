import kit
from kit import T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.write("lectures/services/notes.py", '''
"""Makes notes by counting words. No AI needed."""
import random
import re
from collections import Counter

COMMON_WORDS = set("""
a about above after again all also an and another any are as at away back be because been before
being below between both but by called can certain change changes could did different do does down each
ends every example examples first for from get gets give gives given go goes good had has have help
her here his how if in into is it its let like make makes many may mean means more morning most much
must need needs new next no not now of on one only or other our out over own people please point
remember same say says see she should so some study such take takes than that the their them then
there these they think this three through time to today together too two under unless up us use
uses usually very want was way we well were what when where which while who will with without you
your learn class lecture hello everyone
""".split())


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\\s+", text) if s.strip()]


def key_words(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [word for word in words if len(word) > 3 and word not in COMMON_WORDS]


def best_sentences(sentences, counts, how_many):
    """Chooses the sentences whose words are used most often in the whole lecture."""
    def score(sentence):
        words = key_words(sentence)
        # Very short sentences say little, so they get no points.
        return sum(counts[word] for word in words) / len(words) if len(words) > 2 else 0

    best = sorted(sentences, key=score, reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order


def make_sections(sentences, counts, size=5):
    sections = []
    for start in range(0, len(sentences), size):
        part = sentences[start:start + size]
        # The heading is made from the two most common words of this part.
        top = Counter(key_words(" ".join(part))).most_common(2)
        heading = ", ".join(word for word, _ in top).capitalize() or "Notes"
        sections.append({"heading": heading, "points": best_sentences(part, counts, 3)})
    return sections


def make_questions(sentences, counts, how_many=5):
    """Hides one important word in a sentence and offers four choices."""
    chooser = random.Random(0)  # the same lecture always gives the same quiz
    words = [word for word, _ in counts.most_common(25)]
    questions, used = [], set()
    # "This is called..." is unclear without the sentence before it, so we skip such sentences.
    clear = [s for s in sentences if s.split()[0] not in ("This", "These", "It", "They")]
    for sentence in best_sentences(clear, counts, how_many * 2):
        inside = [word for word in words if word in key_words(sentence) and word not in used]
        if not inside or len(questions) == how_many:
            continue
        answer = inside[0]
        # A wrong choice must not be in the sentence or look like the answer.
        wrong = [w for w in words if w not in key_words(sentence) and w[:4] != answer[:4]]
        if len(wrong) < 3:
            continue
        used.add(answer)
        text = re.sub(rf"\\b{answer}\\b", "_____", sentence, flags=re.IGNORECASE)
        options = chooser.sample(wrong, 3) + [answer]
        chooser.shuffle(options)
        questions.append({"text": text, "options": options, "answer": answer})
    return questions


def make_notes(text):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    return {
        "summary": best_sentences(sentences, counts, 4),
        "sections": make_sections(sentences, counts),
        "questions": make_questions(sentences, counts),
    }
''')
    o.replace(V, "from .models import Lecture\n", "from .models import Lecture\nfrom .services.notes import make_notes\n")
    o.append(V, '''

@login_required
def lecture_notes(request, pk):
    lecture = get_object_or_404(Lecture.objects.visible_to(request.user), pk=pk)
    if not lecture.transcript:
        messages.error(request, "Add a transcript first.")
        return redirect("lecture_detail", pk=lecture.pk)
    context = {"lecture": lecture, "notes": make_notes(lecture.transcript)}
    return render(request, "lectures/lecture_notes.html", context)
''')
    o.replace(U, '''name="lecture_audio"),
''', '''name="lecture_audio"),
    path("lectures/<int:pk>/notes/", views.lecture_notes, name="lecture_notes"),
''')
    o.replace(T + "lecture_detail.html", '''      {{ lecture.transcript|linebreaks }}
''', '''      {% if user.is_authenticated %}
        <a class="btn btn-brand mb-3" href="{% url 'lecture_notes' lecture.pk %}">Make notes</a>
      {% endif %}
      {{ lecture.transcript|linebreaks }}
''')
    o.write(T + "lecture_notes.html", '''
{% extends "lectures/base.html" %}

{% block title %}Notes | Lecture Notes{% endblock %}

{% block content %}
<a href="{% url 'lecture_detail' lecture.pk %}">Back to lecture</a>
<h1 class="h3 mt-3">Notes: {{ lecture.title }}</h1>
{% include "lectures/_notes.html" %}
<div class="card card-body">
  <h2 class="h5">Quiz</h2>
  {% for question in notes.questions %}
  <p class="mb-1">{{ forloop.counter }}. {{ question.text }}</p>
  <p class="mb-1 text-secondary">{{ question.options|join:" | " }}</p>
  <details class="mb-3"><summary>Show answer</summary>{{ question.answer }}</details>
  {% empty %}
  <p class="mb-0">This lecture is too short for a quiz.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "_notes.html", '''
<div class="card card-body mb-3">
  <h2 class="h5">Summary</h2>
  <ul class="mb-0">
    {% for sentence in notes.summary %}<li>{{ sentence }}</li>{% endfor %}
  </ul>
</div>
<div class="card card-body mb-3">
  <h2 class="h5">Notes</h2>
  {% for section in notes.sections %}
  <h3 class="h6 mt-2">{{ section.heading }}</h3>
  <ul>{% for point in section.points %}<li>{{ point }}</li>{% endfor %}</ul>
  {% endfor %}
</div>
''')


LESSON = dict(
    title="Main logic: summary, notes and quiz",
    goal="Find the important sentences of a lecture with plain Python and turn them into notes and a quiz.",
    outcomes=["Count important words with Counter", "Choose the best sentences for a summary", "Make a fill-in quiz from the text"],
    analogy="When a teacher repeats a word many times, students underline it. Our program does the same. It finds repeated words and keeps the sentences that contain them.",
    concepts=[("Common words", "Words such as the, is and we. They appear everywhere, so we ignore them."),
              ("Word frequency", "How many times a word appears in the lecture."),
              ("Extractive summary", "A summary made from sentences of the original text. Nothing new is written.")],
    code=[("lectures/services/notes.py", "def best_sentences", 9, "Choose the best sentences", ["A sentence scores high when its words are used often.", "We divide by the number of words, so long sentences do not always win.", "The result keeps the original order."]),
          ("lectures/services/notes.py", "answer = inside[0]", 10, "Hide one word", ["The answer is the most frequent word of the sentence.", "`w[:4]` stops plant and plants from both being choices."]),
          ("lectures/services/notes.py", "def make_notes", 8, "Put it together", ["One dictionary holds the summary, notes and quiz.", "Later the AI must return the same shape."])],
    run=kit.RUN, open="http://127.0.0.1:8000/lectures/",
    build=["Write `split_sentences` and `key_words`.", "Write `best_sentences` and test it in the shell.", "Write `make_sections` and `make_questions`.", "Add the `lecture_notes` view and URL.", "Create `lecture_notes.html` and `_notes.html`.", "Test with the lecture Photosynthesis in plants."],
    expected=["The summary has 4 sentences from the lecture", "Notes are shown in groups with headings", "The quiz has 5 questions with four choices each"],
    mistakes=[("The top words are `the` and `is`", "Remove the common words before counting."),
              ("`division by zero`", "Handle a sentence that has no important words."),
              ("The quiz changes on every refresh", "Use `random.Random(0)`, so the choices stay the same.")],
    task=["Split the lecture into sentences.", "Count the important words.", "Show the 4 best sentences as a summary.", "Make 5 fill-in questions with four choices."],
    done=["Every summary sentence is really in the lecture", "The answer is always one of the four choices"],
    extra="Let the user choose a short, medium or long summary.",
    quiz=[("Why do we ignore common words?", "They appear in every text, so they do not show the topic."),
          ("What is an extractive summary?", "A summary made by choosing sentences from the text."),
          ("Can this method write a new sentence?", "No. It only selects sentences that already exist.")])
