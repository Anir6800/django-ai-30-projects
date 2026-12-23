import kit
from kit import T, V
from text import K


def code(o):
    o = K.ops(o)
    o.write("interview/services/scorer.py", '''
"""Marks an answer with simple rules. No AI needed."""
import re

FILLERS = ["um", "uh", "hmm", "basically", "actually", "you know", "i mean", "sort of"]


def count_phrase(phrase, text):
    # The letter before and after must not be part of a longer word. A final "s" is fine.
    pattern = r"(?<!\\w)" + re.escape(phrase.strip().lower()) + r"s?(?!\\w)"
    return len(re.findall(pattern, text.lower()))


def has_point(point, text):
    """A point such as "table/tables" is found if one of its names is in the text."""
    return any(count_phrase(name, text) for name in point.split("/") if name.strip())


def score_answer(text, key_points):
    points = [point.strip() for point in key_points.split(",") if point.strip()]
    found = [point for point in points if has_point(point, text)]
    missed = [point for point in points if point not in found]
    words = len(text.split())
    fillers = sum(count_phrase(filler, text) for filler in FILLERS)

    point_marks = 70 * len(found) / len(points) if points else 0
    length_marks = 20 * min(words, 30) / 30
    clear_marks = max(0, 10 - 2 * fillers) if words >= 10 else 0
    return {
        "score": round(point_marks + length_marks + clear_marks),
        "found": [point.split("/")[0] for point in found],
        "missed": [point.split("/")[0] for point in missed],
        "words": words,
        "fillers": fillers,
    }


def review(answers):
    """Marks every answer and calculates the average."""
    results = [
        {"question_text": a.question_text, "text": a.text, "by_voice": a.by_voice,
         **score_answer(a.text, a.key_points)}
        for a in answers
    ]
    average = sum(result["score"] for result in results) / len(results) if results else 0
    return {"score": round(average), "answers": results}
''')
    o.replace(V, "from .services.session", "from .services.scorer import review\nfrom .services.session")
    o.replace(V, '''    context = {"interview": interview, "answers": interview.answers.all()}
    return render(request, "interview/interview_detail.html", context)
''', '''    if next_answer(interview):
        return go_next(interview)  # the interview is not finished yet
    result = review(interview.answers.all())
    context = {"interview": interview, "result": result, "answers": result["answers"]}
    return render(request, "interview/interview_detail.html", context)
''')
    o.write(T + "interview_detail.html", '''
{% extends "interview/base.html" %}

{% block title %}Result | Mock Interview Room{% endblock %}

{% block content %}
<h1 class="h3">{{ interview }}</h1>
{% include "interview/_result.html" %}
<a class="btn btn-brand" href="{% url 'interview_start' %}">Start a new interview</a>
{% endblock %}
''')
    o.write(T + "_result.html", '''
<div class="card card-body mb-3">
  <div class="d-flex justify-content-between">
    <span class="fw-semibold">Interview score</span>
    <span class="fs-4 fw-bold">{{ result.score }}%</span>
  </div>
  <div class="progress" role="progressbar" aria-label="Interview score"
       aria-valuenow="{{ result.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ result.score }}%; background: var(--brand)"></div>
  </div>
  <p class="small text-secondary mt-2 mb-0">
    Each answer: 70 marks for key points, 20 for length, 10 for few filler words.
  </p>
</div>
{% for answer in answers %}
<div class="card card-body mb-3">
  <div class="d-flex justify-content-between gap-3">
    <h2 class="h6">{{ forloop.counter }}. {{ answer.question_text }}</h2>
    <strong>{{ answer.score }}%</strong>
  </div>
  <p>{{ answer.text|default:"Skipped" }}</p>
  <p class="mb-1">Found:
    {% for p in answer.found %}<span class="badge text-bg-success me-1">{{ p }}</span>{% empty %}none{% endfor %}</p>
  <p class="mb-1">Missed:
    {% for p in answer.missed %}<span class="badge text-bg-danger me-1">{{ p }}</span>{% empty %}none{% endfor %}</p>
  <small class="text-secondary">
    {{ answer.words }} words | {{ answer.fillers }} filler words | {% if answer.by_voice %}Voice{% else %}Typed{% endif %}
  </small>
</div>
{% endfor %}
''')


LESSON = dict(
    title="Main logic: score the answers",
    goal="Mark every answer with simple Python rules and show which key points were missed.",
    outcomes=["Search text for whole words", "Give marks with a clear formula", "Show found and missed points"],
    analogy="A teacher checks an exam with an answer key. Each expected point gets marks. A very short answer or too many `um` words loses a few marks. Our scorer works the same way.",
    concepts=[("Key point", "A word or idea that a good answer should have."),
              ("Weighted score", "Parts with different marks: 70 for points, 20 for length, 10 for clear speech."),
              ("Filler word", "A word such as um or basically that adds no meaning.")],
    code=[("interview/services/scorer.py", "point_marks =", 10, "The marks formula", ["Key points matter most: 70 marks.", "30 words are enough for full length marks.", "Each filler word costs 2 of the last 10 marks."]),
          ("interview/services/scorer.py", "def count_phrase", 4, "Find whole words only", ["`um` must not be found inside `number`.", "`s?` also accepts the plural, such as packages."]),
          ("interview/services/scorer.py", "def has_point", 3, "Accept another name", ["`primary key/pk` means either name is fine.", "`any` stops at the first name it finds."])],
    run=kit.RUN, open="http://127.0.0.1:8000/interviews/start/",
    build=["Write `services/scorer.py`.", "Use `review` in the `interview_detail` view.", "Create `_result.html` with a progress bar and badges.", "Start a Python Developer interview.", "Copy answers from `samples/sample_answers.txt` to test."],
    expected=["The result page shows one score for the interview", "Green badges are key points you said", "Red badges are key points you missed"],
    mistakes=[("`um` is counted inside other words", "Check the letters before and after the word in the pattern."),
              ("`division by zero`", "Handle a question that has no key points."),
              ("A correct answer gets a low score", "The scorer looks for words, not meaning. Add more names with a slash.")],
    task=["Write a function that finds key points in an answer.", "Count words and filler words.", "Calculate marks out of 100.", "Show found points, missed points and the average score."],
    done=["An empty answer gets 0", "An answer with all key points and 30 clear words gets 100"],
    extra="Take away marks when an answer is longer than 200 words.",
    quiz=[("An answer has 2 of 4 key points, 30 words and no fillers. What is the score?", "35 + 20 + 10 = 65"),
          ("Why do we use a slash in key points?", "To accept different names for the same idea."),
          ("What can this scorer not do?", "It cannot understand meaning. It only finds words.")])
