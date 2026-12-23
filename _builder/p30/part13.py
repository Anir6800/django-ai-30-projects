import kit
from kit import T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.write("news/services/signs.py", '''
"""Finds words that can show feelings or one side. It does not check if a story is true."""
import re

# kind: (label, reason, words)
KINDS = {
    "emotional": ("Emotional", "Makes the reader feel something, not only know something.", [
        "amazing", "awful", "brilliant", "brutal", "chaos", "destroy", "destroyed", "destroys",
        "disaster", "disastrous", "furious", "greedy", "hate", "hates", "horrible", "incredible",
        "miracle", "outrageous", "perfect", "ruin", "ruined", "shameful", "shocking", "stunning",
        "terrible", "terrifying", "wonderful",
    ]),
    "absolute": ("Absolute", "Leaves no room for exceptions. Real life usually has some.", [
        "all their", "always", "completely", "every single", "everyone",
        "everything", "forever", "never", "no one", "nobody", "nothing", "totally",
    ]),
    "one-sided": ("One-sided", "Shows the writer's opinion or doubt as if it were a fact.", [
        "claims", "clearly", "of course", "obviously", "refuses to admit", "so-called",
        "without doubt", "must stop", "do not want you to know",
    ]),
    "unnamed": ("Unnamed source", "Does not say who said it, so it cannot be checked.", [
        "everyone knows", "experts say", "it is said", "many people say", "some people say",
        "sources say", "studies show", "people are saying",
    ]),
}
KIND_OF = {word: kind for kind, (_, _, words) in KINDS.items() for word in words}
# Longer phrases come first, so "everyone knows" is found before "everyone".
PATTERN = re.compile(
    r"\\b(" + "|".join(re.escape(w) for w in sorted(KIND_OF, key=len, reverse=True)) + r")\\b",
    re.IGNORECASE,
)


def split_signs(text):
    """Cuts the text into pieces. A piece with a sign also has a kind."""
    pieces = []
    for part in PATTERN.split(text):
        if part:
            pieces.append({"text": part, "kind": KIND_OF.get(part.lower(), "")})
    return pieces


def find_signs(text):
    return [piece for piece in split_signs(text) if piece["kind"]]


def count_kinds(signs):
    return {kind: sum(sign["kind"] == kind for sign in signs) for kind in KINDS}


def signs_per_100_words(sign_count, text):
    words = len(text.split())
    return round(100 * sign_count / words, 1) if words else 0


def level(rate):
    if rate < 1:
        return "Few signs"
    return "Some signs" if rate < 4 else "Many signs"


def explain(pieces):
    """One row for each different word, for the table under the story."""
    rows = {}
    for piece in pieces:
        if piece["kind"]:
            word = piece["text"].lower()
            label, reason, _ = KINDS[piece["kind"]]
            row = rows.setdefault(word, {
                "word": word, "kind": piece["kind"], "label": label, "reason": reason, "count": 0,
            })
            row["count"] += 1
    return list(rows.values())
''')
    o.write("news/services/summary.py", '''
"""Makes a short summary by counting words. No AI needed. It works for English text."""
import re
from collections import Counter

from .signs import find_signs

COMMON_WORDS = set("""
a about after again also an and another any are as at be because been before both but by can could did
do does each for from get gets had has have he her his how if in into is it its last many may more most
new next no not now of on one only or other our out over said same say says she should so some such than
that the their them then there these they this three to two until up very was we were what when where
which while who will with would you your
""".split())


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\\s+", text)
    return [part.strip() for part in parts if part.strip()]


def key_words(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [word for word in words if len(word) > 2 and word not in COMMON_WORDS]


def sentence_score(sentence, counts):
    words = key_words(sentence)
    if len(words) < 3:
        return 0  # very short sentences say little
    score = sum(counts[word] for word in words) / len(words)
    # Every sign makes the score smaller, so calm sentences often win.
    return score / (1 + 3 * len(find_signs(sentence)))


def make_summary(text, how_many=3):
    sentences = split_sentences(text)
    counts = Counter(key_words(text))
    best = sorted(sentences, key=lambda s: sentence_score(s, counts), reverse=True)[:how_many]
    return [sentence for sentence in sentences if sentence in best]  # original order
''')
    o.replace(V, "from .models import Article\n", "from .models import Article\nfrom .services import signs\nfrom .services.summary import make_summary\n")
    o.append(V, '''

@login_required
def article_check(request, pk):
    article = get_object_or_404(Article.objects.visible_to(request.user), pk=pk)
    pieces = signs.split_signs(article.text)
    found = [piece for piece in pieces if piece["kind"]]
    rate = signs.signs_per_100_words(len(found), article.text)
    context = {
        "article": article,
        "report": {
            "points": make_summary(article.text), "pieces": pieces, "rate": rate,
            "sign_count": len(found), "level": signs.level(rate), "rows": signs.explain(pieces),
        },
    }
    return render(request, "news/article_check.html", context)
''')
    o.replace(U, '''    path("articles/<int:pk>/",''', '''    path("articles/<int:pk>/check/", views.article_check, name="article_check"),
    path("articles/<int:pk>/",''')
    o.replace(T + "article_detail.html", '''    {{ article.text|linebreaks }}
''', '''    {% if user.is_authenticated %}
      <a class="btn btn-brand mb-3" href="{% url 'article_check' article.pk %}">Check this story</a>
    {% endif %}
    {{ article.text|linebreaks }}
''')
    o.write(T + "article_check.html", '''
{% extends "news/base.html" %}

{% block title %}Check | Fair Reader{% endblock %}

{% block content %}
<a href="{% url 'article_detail' article.pk %}">Back to article</a>
<h1 class="h3 mt-3">{{ article.title }}</h1>
<p class="text-secondary">{{ article.source_name }}</p>
{% include "news/_report.html" %}
{% endblock %}
''')
    o.write(T + "_report.html", '''
<p class="alert alert-light border">
  <strong>This shows language signs, not truth.</strong>
  A calm story can be wrong, and an emotional story can be right.
</p>
<div class="card card-body mb-3">
  <h2 class="h5">Summary</h2>
  <ul class="mb-0">
    {% for sentence in report.points %}<li>{{ sentence }}</li>{% endfor %}
  </ul>
</div>
<div class="card card-body mb-3">
  <h2 class="h5">{{ report.level }}
    <span class="text-secondary fs-6">{{ report.sign_count }} found, {{ report.rate }} in every 100 words</span>
  </h2>
  <p class="story mb-0">{% for piece in report.pieces %}{% if piece.kind %}<mark class="sign {{ piece.kind }}">{{ piece.text }}</mark>{% else %}{{ piece.text }}{% endif %}{% endfor %}</p>
</div>
{% if report.rows %}
<div class="card card-body mb-3">
  <h2 class="h5">Why are these words marked?</h2>
  <div class="table-responsive">
    <table class="table mb-0">
      <thead><tr><th>Word</th><th>Sign</th><th>Reason</th><th>Times</th></tr></thead>
      <tbody>
        {% for row in report.rows %}
        <tr>
          <td><mark class="sign {{ row.kind }}">{{ row.word }}</mark></td>
          <td>{{ row.label }}</td><td>{{ row.reason }}</td><td>{{ row.count }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
</div>
{% endif %}
''')
    o.append("news/static/news/style.css", '''
.story { white-space: pre-line; line-height: 1.9; }
.sign { padding: 0.1rem 0.3rem; border-radius: 0.25rem; border-bottom: 2px solid; }
.sign.emotional { background: #fee2e2; border-color: #b91c1c; }
.sign.absolute { background: #fef3c7; border-color: #b45309; }
.sign.one-sided { background: #e0e7ff; border-color: #4338ca; }
.sign.unnamed { background: #e2e8f0; border-color: #475569; }
''')


LESSON = dict(
    title="Main logic: signs in the language",
    goal="Mark emotional, absolute and one-sided words with a reason, and make a short summary.",
    outcomes=["Search many words with one pattern", "Show marked text safely", "Measure signs fairly with a rate"],
    analogy="A cricket commentator can shout about an unbelievable shot, or simply say four runs. Both describe the same ball. Our app marks the words that add feeling, so you can see the plain event behind them.",
    concepts=[("Bias", "Showing one side more than the other. Word choice can be a sign of it."),
              ("Regular expression", "A search pattern. Ours looks for whole words only."),
              ("Rate", "Signs in every 100 words, so short and long stories can be compared.")],
    code=[("news/services/signs.py", "def split_signs", 7, "Cut the text into pieces", ["`PATTERN.split` keeps the found words in the list.", "Pieces are printed one by one, so user text is always escaped."]),
          ("news/services/signs.py", "def signs_per_100_words", 9, "Compare fairly", ["10 signs in a long story are less than 10 in a short one.", "The limits 1 and 4 are our own choice, not a scientific rule."]),
          ("news/services/summary.py", "def sentence_score", 7, "Prefer calm sentences", ["Often used words show the topic.", "A sentence with signs gets a smaller score."])],
    run=kit.RUN, open="http://127.0.0.1:8000/articles/",
    build=["Write the word lists and reasons in `services/signs.py`.", "Write `split_signs`, `signs_per_100_words` and `level`.", "Write `make_summary` in `services/summary.py`.", "Add the `article_check` view and URL.", "Create `article_check.html` and `_report.html`.", "Compare the two sample stories about the bus lane."],
    expected=["The calm bus story has no marked words", "The Shocking story has many marked words and a reason for each", "Every report says: This shows language signs, not truth"],
    mistakes=[("`never` is marked inside `neverending`", "Use `\\b` on both sides, so only whole words match."),
              ("`everyone` is found but not `everyone knows`", "Put longer phrases first in the pattern."),
              ("HTML from a story runs in the page", "Never use `|safe` for user text. Print each piece normally.")],
    task=["Write four lists of words, each with a reason.", "Mark the words in the story.", "Show the number of signs in every 100 words.", "Show a summary with 3 sentences."],
    done=["Both bus stories give different results", "The page never says that a story is true or false"],
    extra="Do not mark words inside quotation marks, because they belong to the speaker.",
    quiz=[("Does a marked word prove that a story is false?", "No. It only shows how the story is written."),
          ("Why do we use signs in every 100 words?", "A long story naturally has more words, so a rate is fairer."),
          ("Why do we show a reason?", "The reader can agree or disagree. A number alone explains nothing.")])
