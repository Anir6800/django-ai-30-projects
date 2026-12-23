import kit
from kit import T, V
from text import K


def code(o):
    o = K.ops(o)
    o.write("speaking/services/__init__.py", "")
    o.write("speaking/services/compare.py", '''
"""Compares the words of a phrase with the words that were heard. No AI needed."""
import unicodedata
from difflib import SequenceMatcher
from itertools import zip_longest

CLOSE = 0.6  # 1.0 means the same spelling, 0.0 means nothing in common


def split_words(text):
    """Small letters, no punctuation. Works for Hindi and for accents too."""
    text = unicodedata.normalize("NFC", text).casefold().replace("\\u2019", "'").replace("-", " ")
    # L = letters, M = marks (such as Hindi vowel signs), N = numbers
    words = (
        "".join(c for c in word if c == "'" or unicodedata.category(c)[0] in "LMN")
        for word in text.split()
    )
    return [word for word in words if word]


def compare_pair(word, heard):
    if not word:
        return {"word": heard, "heard": heard, "status": "extra"}
    if not heard:
        return {"word": word, "heard": "", "status": "missed"}
    if word == heard:
        return {"word": word, "heard": heard, "status": "correct"}
    likeness = SequenceMatcher(None, word, heard).ratio()
    status = "close" if likeness >= CLOSE else "missed"
    return {"word": word, "heard": heard, "status": status}


def compare(phrase, said):
    target, spoken = split_words(phrase), split_words(said)
    words = []
    for _, a, b, c, d in SequenceMatcher(None, target, spoken, autojunk=False).get_opcodes():
        for word, heard in zip_longest(target[a:b], spoken[c:d], fillvalue=""):
            words.append(compare_pair(word, heard))

    correct = sum(item["status"] == "correct" for item in words)
    close = sum(item["status"] == "close" for item in words)
    longest = max(len(target), len(spoken), 1)  # extra words make the score lower
    return {
        "score": round(100 * (correct + close / 2) / longest),
        "words": words,
        "missed": [item["word"] for item in words if item["status"] in ("close", "missed")],
    }
''')
    o.replace(V, "import Phrase\n", "import Phrase\nfrom .services.compare import compare\n")
    o.replace(V, '''        context["said"] = form.cleaned_data["said"]
''', '''        said = form.cleaned_data["said"]
        context["result"] = {**compare(phrase.text, said), "said": said}
''')
    o.replace(T + "practice.html", '''    {% if said %}
      <div class="card card-body mt-3">
        <h2 class="h6">We received</h2>
        <p class="mb-0" lang="{{ phrase.language.code }}">{{ said }}</p>
      </div>
    {% endif %}
''', '''    {% if result %}
      <div class="mt-3">{% include "speaking/_result.html" %}</div>
    {% endif %}
''')
    o.write(T + "_result.html", '''
<div class="card card-body mb-3">
  <div class="d-flex justify-content-between">
    <span class="fw-semibold">Word score</span>
    <span class="fs-4 fw-bold">{{ result.score }}%</span>
  </div>
  <div class="progress" role="progressbar" aria-label="Word score"
       aria-valuenow="{{ result.score }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ result.score }}%; background: var(--brand)"></div>
  </div>
  <p class="small text-secondary mt-2 mb-0">
    The score compares words, not sound. The browser can also hear a correct word wrongly.
  </p>
</div>
<div class="card card-body mb-3">
  <h2 class="h6">Your words</h2>
  <div class="d-flex flex-wrap gap-3" lang="{{ phrase.language.code }}">
    {% for item in result.words %}
    <div class="word word-{{ item.status }}">
      <strong>{{ item.word }}</strong>
      <small lang="en">{{ item.status }}</small>
      {% if item.heard and item.heard != item.word %}<small><span lang="en">heard:</span> {{ item.heard }}</small>{% endif %}
    </div>
    {% endfor %}
  </div>
  <p class="mt-3 mb-0">You said: <span lang="{{ phrase.language.code }}">{{ result.said }}</span></p>
</div>
''')
    o.append("speaking/static/speaking/style.css", '''
.word { padding: .4rem .8rem; border-radius: .5rem; text-align: center; border-bottom: 4px solid; }
.word small { display: block; }
.word-correct { background: #dcfce7; border-color: #15803d; }
.word-close { background: #fef9c3; border-color: #a16207; }
.word-missed { background: #fee2e2; border-color: #b91c1c; }
.word-extra { background: #e2e8f0; border-color: #475569; }
''')


LESSON = dict(
    title="Main logic: compare the words",
    goal="Compare the phrase with the heard text, mark every word and calculate a score.",
    outcomes=["Clean text in many languages", "Compare two lists with difflib", "Give a fair score with simple maths"],
    analogy="Put two rows of beads side by side. Where the colours are the same, tick them. If a bead is missing or has a different colour, mark it. Our program does this with words.",
    concepts=[("difflib", "A Python library that finds how two lists or words are different."),
              ("Normalize", "Change text to one form, so Hello, and hello are the same word."),
              ("Likeness", "A number from 0 to 1. From 0.6 we call the word close.")],
    code=[("speaking/services/compare.py", "for _, a, b", 3, "Walk through both lists", ["`get_opcodes` finds equal and different parts.", "`zip_longest` pairs the words, and fills empty places with `\"\"`."]),
          ("speaking/services/compare.py", "def compare_pair", 10, "Name each word", ["A word is correct, close, missed or extra.", "`ratio()` compares the letters: `week` and `weak` are close."]),
          ("speaking/services/compare.py", "correct = sum", 5, "Calculate the score", ["A correct word gives 1 point and a close word gives half.", "Extra words make the list longer, so the score goes down."])],
    run=kit.RUN, open="http://127.0.0.1:8000/phrases/1/practice/",
    build=["Write `split_words` and test it with Hindi.", "Write `compare_pair` and `compare`.", "Use `compare` in the practice view.", "Create `_result.html`.", "Add colours for the four kinds of words.", "Type `Good morning how you` for phrase 1 and check the result."],
    expected=["`Good morning how you` gives 80% for phrase 1", "The word `are` is marked as missed", "Each word also has a text label, not only a colour"],
    mistakes=[("Hindi words are cut into pieces", "Keep the letters and also the marks (`M`), because vowel signs are marks."),
              ("`how` and `how?` are different", "Remove punctuation from both texts."),
              ("Saying many extra words still gives 100%", "Divide by the longer list.")],
    task=["Clean both texts and split them into words.", "Mark each word as correct, close, missed or extra.", "Calculate a score out of 100.", "Show the words with colours and labels."],
    done=["The same sentence gives 100%", "Small spelling differences are shown as close"],
    extra="Let the user click a missed word to hear only that word.",
    quiz=[("A phrase has 5 words. You say 4 correctly and miss 1. What is the score?", "80%"),
          ("Does this score measure your accent?", "No. It only compares the words that the browser understood."),
          ("Why do we show a label and a colour?", "Some people cannot see the difference between red and green.")])
