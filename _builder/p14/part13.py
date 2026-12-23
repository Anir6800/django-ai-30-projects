from common import *


def code(o):
    o.write("writer/services/grammar.py", '''
"""Fixes common English mistakes with clear rules. Every change is written down."""
import re

COMMON_MISTAKES = {
    "alot": "a lot", "adress": "address", "begining": "beginning", "cant": "can't",
    "could of": "could have", "definately": "definitely", "didnt": "didn't",
    "discuss about": "discuss", "doesnt": "doesn't", "dont": "don't", "grammer": "grammar",
    "im": "I'm", "ive": "I've", "isnt": "isn't", "more better": "better", "occured": "occurred",
    "pls": "please", "plz": "please", "recieve": "receive", "recieved": "received",
    "return back": "return", "seperate": "separate", "should of": "should have", "teh": "the",
    "thier": "their", "tommorow": "tomorrow", "untill": "until", "wont": "won't",
    "would of": "would have", "writting": "writing",
}
DAYS = "monday|tuesday|wednesday|thursday|friday|saturday|sunday"


def fix_grammar(text):
    """Returns (fixed text, list of changes)."""
    changes = []
    text = text.replace("\\u2019", "'")
    text = replace(text, r"[ \\t]{2,}", " ", "Extra space", changes)
    text = replace(text, r"[ \\t]+([,.!?;:])", r"\\1", "Space before a mark", changes)
    text = replace(text, r"([,;])(?=[A-Za-z])", r"\\1 ", "Space after a comma", changes)
    text = replace(text, r"\\b(?!had\\b|that\\b)(\\w+) \\1\\b", r"\\1", "Double word", changes)
    text = replace_words(text, COMMON_MISTAKES, "Common mistake", changes)
    text = replace(text, r"\\bi\\b(?!\\.\\w)", "I", "Capital I", changes, flags=0)
    text = replace(text, rf"\\b({DAYS})\\b", capital_first, "Capital for a day", changes, flags=0)
    text = replace(text, r"(^|(?<!e\\.g)(?<!i\\.e)[.!?]\\s+|\\n\\s*)([a-z])",
                   lambda m: m[1] + m[2].upper(), "Capital at the start", changes, flags=0)
    if "\\n" not in text:  # a letter with many lines often ends with a name
        text = replace(text, r"(\\w)\\s*$", r"\\1.", "Full stop at the end", changes)
    return text, changes


def capital_first(match):
    return match[0][0].upper() + match[0][1:]


def replace(text, pattern, new, name, changes, flags=re.IGNORECASE):
    """Works like re.sub, but also remembers every change."""
    def change(match):
        after = new(match) if callable(new) else match.expand(new)
        changes.append({"name": name, "before": match[0], "after": after})
        return after

    return re.sub(pattern, change, text, flags=flags)


def replace_words(text, words, name, changes):
    """Replaces whole words or phrases and keeps a capital first letter."""
    longest_first = sorted(words, key=len, reverse=True)
    pattern = r"\\b(" + "|".join(map(re.escape, longest_first)) + r")\\b(?!')"

    def pick(match):
        after = words[match[0].lower()]
        return after[0].upper() + after[1:] if match[0][0].isupper() else after

    return replace(text, pattern, pick, name, changes)
''')
    o.write("writer/services/tone.py", '''
"""Changes the tone of a text with word lists."""
import re

from .grammar import replace_words

TONE_WORDS = {
    "formal": {
        "hi": "hello", "hey": "hello", "thanks": "thank you", "wanna": "want to", "gonna": "going to",
        "can't": "cannot", "don't": "do not", "won't": "will not", "didn't": "did not",
        "doesn't": "does not", "isn't": "is not", "i'm": "I am", "i've": "I have", "guys": "everyone",
        "asap": "as soon as possible", "kids": "children", "mam": "Madam", "sir": "Sir",
    },
    "friendly": {
        "dear sir or madam": "hi", "cannot": "can't", "do not": "don't", "will not": "won't",
        "did not": "didn't", "does not": "doesn't", "kindly": "please", "require": "need",
        "assistance": "help", "regarding": "about", "attend": "come to",
        "at your earliest convenience": "when you have time", "yours faithfully": "best wishes",
    },
    "simple": {
        "in order to": "to", "utilize": "use", "utilized": "used", "commence": "start",
        "commenced": "started", "approximately": "about", "prior to": "before",
        "numerous": "many", "purchase": "buy", "purchased": "bought", "terminate": "end",
        "demonstrate": "show", "demonstrates": "shows", "due to the fact that": "because",
        "assistance": "help", "subsequently": "later", "in the event that": "if",
    },
}


def change_tone(text, tone):
    """Returns (new text, list of changes)."""
    changes = []
    text = replace_words(text, TONE_WORDS[tone], f"{tone.title()} word", changes)
    # A new word at the start of a sentence may need a capital letter again.
    text = re.sub(r"(?:^|[.!?]\\s+)[a-z]", lambda m: m[0][:-1] + m[0][-1].upper(), text)
    return text, changes
''')
    o.write("writer/services/diff.py", '''
"""Compares two texts word by word, so the page can colour the changes."""
import re
from difflib import SequenceMatcher


def compare_words(before, after):
    """Returns pieces such as {"kind": "same", "text": "..."}; other kinds are "old" and "new"."""
    a = re.findall(r"\\S+\\s*", before)
    b = re.findall(r"\\S+\\s*", after)
    pieces = []
    for action, a1, a2, b1, b2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if action == "equal":
            pieces.append({"kind": "same", "text": "".join(b[b1:b2])})
            continue
        if a1 < a2:
            pieces.append({"kind": "old", "text": "".join(a[a1:a2])})
        if b1 < b2:
            pieces.append({"kind": "new", "text": "".join(b[b1:b2])})
    return pieces
''')
    o.append(F, '''

class RewriteForm(BootstrapMixin, forms.Form):
    draft = forms.ModelChoiceField(queryset=Draft.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["draft"].queryset = Draft.objects.visible_to(user)
''')
    o.replace(V, "import DraftForm, SignUpForm\nfrom .models import Draft\nfrom .services.counter import count_text\n", "import DraftForm, RewriteForm, SignUpForm\nfrom .models import Draft\nfrom .services.counter import count_text\nfrom .services.diff import compare_words\nfrom .services.grammar import fix_grammar\nfrom .services.tone import change_tone\n")
    o.append(V, '''

@login_required
def rewrite_draft(request):
    form = RewriteForm(request.POST or None, user=request.user, initial=request.GET)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        draft = form.cleaned_data["draft"]
        fixed, changes = fix_grammar(draft.text)
        text, tone_changes = change_tone(fixed, draft.tone)
        context["result"] = {
            "draft": draft, "text": text, "changes": changes + tone_changes,
            "pieces": compare_words(draft.text, text),
        }
    return render(request, "writer/rewrite.html", context)
''')
    o.replace(U, "]\n", '''    path("rewrite/", views.rewrite_draft, name="rewrite_draft"),
]
''')
    o.write(T + "rewrite.html", page("Rewrite", '''
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Rewrite</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "writer/_fields.html" %}
      <button class="btn btn-brand" type="submit">Improve my text</button>
    </form>
    <p class="mt-3">New text? <a href="{% url 'draft_create' %}">Add a draft</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      <h2 class="h4">{{ result.draft.title }}: {{ result.draft.get_tone_display }}</h2>
      {% include "writer/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose a draft. The new text will appear here.</p>
    {% endif %}
  </div>
</div>'''))
    o.write(T + "_result.html", '''
<div class="card card-body mb-3">
  <h3 class="h6">New text</h3>
  <p class="keep-lines mb-0">{{ result.text }}</p>
</div>
<div class="card card-body mb-3">
  <h3 class="h6">What changed? <small class="text-secondary fw-normal">Red is the old text. Green is the new text.</small></h3>
  <p class="keep-lines mb-0">{% for piece in result.pieces %}{% if piece.kind == "old" %}<del>{{ piece.text }}</del>{% elif piece.kind == "new" %}<ins>{{ piece.text }}</ins>{% else %}{{ piece.text }}{% endif %}{% endfor %}</p>
</div>
<div class="card card-body">
  <h3 class="h6">Rules used ({{ result.changes|length }} changes)</h3>
  <ul class="mb-0">
    {% for change in result.changes %}
      <li><strong>{{ change.name }}:</strong> "{{ change.before }}" became "{{ change.after }}"</li>
    {% empty %}
      <li>Our rules found nothing to change.</li>
    {% endfor %}
  </ul>
</div>
''')
    o.append("writer/static/writer/style.css", '''
.keep-lines { white-space: pre-wrap; overflow-wrap: anywhere; }
del { background: #fee2e2; color: #991b1b; }
ins { background: #dcfce7; color: #166534; text-decoration: none; }
''')
    o.replace(T + "draft_detail.html", '''    {% if draft.owner == user %}
''', '''    <a class="btn btn-brand btn-sm" href="{% url 'rewrite_draft' %}?draft={{ draft.pk }}">Rewrite this text</a>
    {% if draft.owner == user %}
''')
    first_private_nav(o, "rewrite_draft", "Rewrite")


LESSON = dict(
    title="Main logic: fix mistakes and change the tone",
    goal="Fix common mistakes with rules, change the tone with word lists and show every change in colour.",
    outcomes=["Replace text with regex and remember each change", "Use dictionaries as word lists", "Compare two texts with difflib"],
    analogy="Your English teacher corrects an essay with a red pen. You see the wrong word and the right word together. That is how you learn, and our app does the same.",
    concepts=[("Rule", "A pattern and its correction, such as two equal words in a row."),
              ("Dictionary", "Pairs such as `utilize: use`. Python finds the new word quickly."),
              ("difflib", "A part of Python that finds what is different between two texts.")],
    code=[("writer/services/grammar.py", "def replace(text", 8, "Replace and remember", ["`change` runs once for every match.", "Each change is saved with its name, the old text and the new text."]),
          ("writer/services/tone.py", "def change_tone", 7, "Change the tone", ["The word list depends on the tone.", "New words at the start of a sentence get a capital letter."]),
          ("writer/services/diff.py", "a = re.findall", 12, "Find the differences", ["Both texts are cut into words.", "Equal parts stay plain. Changed parts become old and new."])],
    run=RUN, open=URL + "rewrite/",
    build=["Write `services/grammar.py` with one rule after another.", "Write `services/tone.py` with three word lists.", "Write `services/diff.py`.", "Create `RewriteForm`, the view and the URL.", "Create `rewrite.html` and `_result.html`.", "Test with `Leave request to a teacher`."],
    expected=["`the the` becomes `the` and `i` becomes `I`", "Old words are red and new words are green", "The list shows the rule for every change"],
    mistakes=[("`i` changes inside other words", "Use `\\b` on both sides, so only the full word matches."),
              ("`had had` loses one word", "Some double words are correct. Skip `had` and `that`."),
              ("A long phrase is not found", "Check long phrases before short words.")],
    task=["Write rules for extra spaces, double words and capital letters.", "Make a list of 10 common mistakes and their corrections.", "Make one word list for each tone.", "Show the old and new words in different colours."],
    done=["Every change is listed with its rule", "A correct text stays the same"],
    extra="Add a rule that writes the names of months with a capital letter. Be careful with may and march.",
    quiz=[("What does \\b mean in a pattern?", "The start or end of a word."),
          ("Why are long phrases checked first?", "So a short word does not break a longer phrase."),
          ("Can rules fix every grammar mistake?", "No. They only know the patterns we wrote.")])
code, LESSON = part(code, LESSON)
