import kit
from kit import T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.write("docs/services/summary.py", '''
"""Makes a summary by counting words. No AI needed. It works for English text."""
import re
from collections import Counter

# How many sentences each length has.
LENGTHS = {"short": 3, "medium": 5, "long": 8}

COMMON_WORDS = set("""
a about above after again all also an and another any are as at away back be because been before being
below between both but by can cannot could did different do does down during each even every example
extra few first for from get gets give gives given go goes good had has have help her here his how if in
inside into is it its just keep kept last less like made make makes many may means more most much must
need needs new next no not now of often on one only or other our out over own per please real same say
says second see she should so some still such take takes than that the their them then there these they
third this three through time to too two under until up us use used uses using usually very want was
way we well were what when where which while who will with without year years you your
""".split())


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\\s+|\\n+", text)
    sentences = [part.strip() for part in parts if part.strip().endswith((".", "!", "?"))]
    # Headings have no full stop, so they are left out.
    return sentences or [" ".join(text.split()[:40])]


def key_words(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [word for word in words if len(word) > 3 and word not in COMMON_WORDS]


def sentence_score(sentence, counts):
    words = key_words(sentence)
    # Very short sentences say little, so they get no points.
    return sum(counts[word] for word in words) / len(words) if len(words) > 3 else 0


def best_sentences(sentences, counts, how_many):
    def score(sentence):
        return sentence_score(sentence, counts)

    best = sorted(sentences, key=score, reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order


def find_keywords(counts, how_many=8):
    """The most frequent words. "panel" and "panels" are counted once."""
    result = []
    for word, _ in counts.most_common(40):
        if word.rstrip("s") not in [other.rstrip("s") for other in result]:
            result.append(word)
    return result[:how_many]


def make_questions(sentences, counts, keywords, how_many=4):
    """One question for each keyword. The answer is a sentence of the document."""
    questions, used = [], set()
    ranked = sorted(sentences, key=lambda s: sentence_score(s, counts), reverse=True)
    for word in keywords:
        answer = next((s for s in ranked if word in key_words(s) and s not in used), None)
        if answer and len(questions) < how_many:
            used.add(answer)
            questions.append({
                "question": f"What does the document say about {word}?", "answer": answer,
            })
    return questions


def make_summary(text, length="medium"):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    keywords = find_keywords(counts)
    return {
        "points": best_sentences(sentences, counts, LENGTHS[length]),
        "keywords": keywords,
        "questions": make_questions(sentences, counts, keywords),
    }


def count_words(points):
    return len(" ".join(points).split())


def percent_shorter(before, after):
    return max(0, round(100 * (1 - after / before))) if before else 0
''')
    o.replace(V, "from .models import Document\n", "from .models import Document\nfrom .services.summary import LENGTHS, count_words, make_summary, percent_shorter\n")
    o.replace(V, '''    return render(request, "docs/document_detail.html", {"document": document})
''', '''    context = {"document": document, "lengths": LENGTHS}
    return render(request, "docs/document_detail.html", context)
''')
    o.append(V, '''

@login_required
def document_summary(request, pk):
    document = get_object_or_404(Document.objects.visible_to(request.user), pk=pk)
    length = request.GET.get("length")
    if length not in LENGTHS:
        length = "medium"
    result = make_summary(document.text, length)
    before, after = len(document.text.split()), count_words(result["points"])
    context = {
        "document": document,
        "summary": {
            **result, "length": length, "words_before": before, "words_after": after,
            "shorter": percent_shorter(before, after),
        },
    }
    return render(request, "docs/document_summary.html", context)
''')
    o.replace(U, '''name="document_file"),
''', '''name="document_file"),
    path("documents/<int:pk>/summary/", views.document_summary, name="document_summary"),
''')
    o.replace(T + "document_detail.html", '''    {{ document.text|linebreaks }}
''', '''    {% if user.is_authenticated %}
      <form method="get" action="{% url 'document_summary' document.pk %}" class="bg-light rounded p-3 mb-3">
        <label class="form-label fw-semibold" for="length">Length of the summary</label>
        <div class="d-flex gap-2">
          <select class="form-select w-auto" name="length" id="length">
            {% for name, count in lengths.items %}
            <option value="{{ name }}" {% if name == "medium" %}selected{% endif %}>{{ name|title }} ({{ count }} sentences)</option>
            {% endfor %}
          </select>
          <button class="btn btn-brand" type="submit">Summarize</button>
        </div>
      </form>
    {% endif %}
    {{ document.text|linebreaks }}
''')
    o.write(T + "document_summary.html", '''
{% extends "docs/base.html" %}

{% block title %}Summary | Smart Summary{% endblock %}

{% block content %}
<a href="{% url 'document_detail' document.pk %}">Back to document</a>
<h1 class="h3 mt-3">Summary: {{ document.title }}</h1>
{% include "docs/_summary.html" %}
{% endblock %}
''')
    o.write(T + "_summary.html", '''
<p class="text-secondary">
  {{ summary.length|title }} summary | {{ summary.words_before }} words became {{ summary.words_after }}
  | <strong>{{ summary.shorter }}% shorter</strong>
</p>
<div class="card card-body mb-3">
  <h2 class="h5">Summary</h2>
  <ul class="mb-0">
    {% for sentence in summary.points %}<li>{{ sentence }}</li>{% endfor %}
  </ul>
</div>
<div class="card card-body mb-3">
  <h2 class="h5">Keywords</h2>
  <div class="d-flex flex-wrap gap-2">
    {% for word in summary.keywords %}<span class="keyword">{{ word }}</span>{% endfor %}
  </div>
</div>
<div class="card card-body mb-3">
  <h2 class="h5">Questions to check yourself</h2>
  {% for item in summary.questions %}
  <details class="mb-2"><summary>{{ item.question }}</summary>
    <p class="ms-3 mt-1 mb-0 text-secondary">{{ item.answer }}</p></details>
  {% empty %}
  <p class="mb-0">This text is too short for questions.</p>
  {% endfor %}
</div>
''')
    o.append("docs/static/docs/style.css", '''
.keyword { background: #fffbeb; border: 1px solid #fde68a; border-radius: 1rem; padding: 0.2rem 0.8rem; }
''')


LESSON = dict(
    title="Main logic: summary and keywords",
    goal="Find the important sentences of a document with plain Python and show keywords and questions.",
    outcomes=["Count important words with Counter", "Choose the best sentences for a summary", "Offer short, medium and long results"],
    analogy="When a report repeats a word many times, that word is the topic. Our program finds the repeated words first. Then it keeps the sentences that contain them, like a reader with a yellow marker.",
    concepts=[("Common words", "Words such as the, is and we. They appear everywhere, so we ignore them."),
              ("Word frequency", "How many times a word appears in the document."),
              ("Extractive summary", "A summary made from sentences of the original text. Nothing new is written.")],
    code=[("docs/services/summary.py", "def sentence_score", 4, "Give each sentence points", ["Often used words give more points.", "We divide by the number of words, so long sentences do not always win."]),
          ("docs/services/summary.py", "def best_sentences", 6, "Choose the best sentences", ["`sorted` puts the highest points first.", "The last line brings back the original order."]),
          ("docs/services/summary.py", "def make_summary", 9, "Put it together", ["`LENGTHS` turns short, medium or long into a number.", "Later the AI must return the same three names."])],
    run=kit.RUN, open="http://127.0.0.1:8000/documents/",
    build=["Write `split_sentences` and `key_words`.", "Write `best_sentences` and test it in the shell.", "Write `find_keywords` and `make_questions`.", "Add the `document_summary` view and URL.", "Add the length form to the detail page.", "Create `document_summary.html` and `_summary.html`."],
    expected=["A medium summary has 5 sentences from the document", "The page shows how much shorter the text is", "Each question opens a sentence from the document"],
    mistakes=[("The top keywords are `the` and `is`", "Remove the common words before counting."),
              ("`division by zero`", "Handle a sentence that has no important words."),
              ("`KeyError: 'xyz'` from the address", "Check that the length is one of the names in `LENGTHS`.")],
    task=["Split the document into sentences.", "Count the important words.", "Show 3, 5 or 8 of the best sentences.", "Show keywords and 4 questions with answers."],
    done=["Every summary sentence is really in the document", "A wrong length in the address still shows a medium summary"],
    extra="Highlight the keywords inside the summary sentences.",
    quiz=[("Why do we ignore common words?", "They appear in every text, so they do not show the topic."),
          ("What is an extractive summary?", "A summary made by choosing sentences from the text."),
          ("Can this method explain an idea in new words?", "No. It only selects sentences that already exist.")])
