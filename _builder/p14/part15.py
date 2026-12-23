from common import *


def code(o):
    o.append(M, '''

class Rewrite(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="rewrites"
    )
    draft = models.ForeignKey(Draft, on_delete=models.CASCADE)
    tone = models.CharField(max_length=10, choices=TONES)
    original = models.TextField()  # a copy, so the colours stay correct after an edit
    text = models.TextField()
    changes = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.draft.title} ({self.tone})"

    @property
    def pieces(self):
        return compare_words(self.original, self.text)
''')
    o.replace(M, "from django.db.models import Q\n", "from django.db.models import Q\n\nfrom .services.diff import compare_words\n")
    o.run("manage.py", "makemigrations", APP, "-n", "rewrite")
    o.write("writer/services/rewriter.py", '''
"""Runs one full rewrite and saves it."""
from writer.models import Rewrite

from .ai import rewrite_text
from .grammar import fix_grammar
from .tone import change_tone


def run_rewrite(user, draft):
    fixed, changes = fix_grammar(draft.text)
    demo_text, tone_changes = change_tone(fixed, draft.tone)
    text, source = rewrite_text(draft.text, draft.tone, demo_text)
    return Rewrite.objects.create(
        owner=user, draft=draft, tone=draft.tone, original=draft.text,
        text=text, source=source, changes=changes + tone_changes,
    )
''')
    text = (o.root / V).read_text(); i = text.index('    context = {"form": form}\n    if request'); end = '    return render(request, "writer/rewrite.html", context)\n'
    j = text.index(end) + len(end)
    o.replace(V, text[i:j], '''    if request.method == "POST" and form.is_valid():
        rewrite = run_rewrite(request.user, form.cleaned_data["draft"])
        return redirect("rewrite_detail", pk=rewrite.pk)
    return render(request, "writer/rewrite.html", {"form": form})
''')
    o.replace(V, '''import Draft
from .services.ai import rewrite_text
from .services.counter import count_text
from .services.diff import compare_words
from .services.grammar import fix_grammar
from .services.tone import change_tone
''', '''import Draft, Rewrite
from .services.counter import count_text
from .services.rewriter import run_rewrite
''')
    o.write(T + "rewrite.html", page("Rewrite", '''
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Rewrite</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "writer/_fields.html" %}
      <button class="btn btn-brand" type="submit">Improve my text</button>
    </form>
    <p class="mt-3">New text? <a href="{% url 'draft_create' %}">Add a draft</a></p>
  </div>
</div>'''))
    history(o, ["Draft", "Tone", "Changes"], ["{{ rewrite.draft.title }}", "{{ rewrite.tone|title }}", "<strong>{{ rewrite.changes|length }}</strong>"],
            '''<a href="{% url 'rewrite_draft' %}">Rewrite a draft</a>''', "Rewrite", related='"draft"', detail_title='''
<h1 class="h3 mt-3">{{ result.draft.title }}</h1>
<p class="text-secondary">
  {{ result.get_tone_display }} | {{ result.created_at|date:"d M Y, h:i A" }}
</p>''')
    o.replace(T + "rewrite_detail.html", '{% extends "writer/base.html" %}\n', '{% extends "writer/base.html" %}\n{% load static %}\n')
    o.replace(T + "_result.html", '''  <p class="keep-lines mb-0">{{ result.text }}</p>
''', '''  <p class="keep-lines" id="new-text">{{ result.text }}</p>
  <div><button class="btn btn-outline-secondary btn-sm" type="button" id="copy-button">Copy text</button></div>
''')
    o.write("writer/static/writer/copy.js", '''
const button = document.getElementById("copy-button");

button.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(document.getElementById("new-text").textContent);
    button.textContent = "Copied";
  } catch {
    button.textContent = "Select the text and press Ctrl+C";
  }
});
''')
    o.append(T + "rewrite_detail.html", '''
{% block scripts %}<script src="{% static 'writer/copy.js' %}"></script>{% endblock %}
''')
    o.replace(A, "import Draft\n", "import Draft, Rewrite\n")
    o.append(A, '''

@admin.register(Rewrite)
class RewriteAdmin(admin.ModelAdmin):
    list_display = ["draft", "owner", "tone", "source", "created_at"]
''')


LESSON = dict(
    title="Save rewrites and show history",
    goal="Save every rewrite so students can open old versions, copy the text and see their mistakes again.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Add a Copy button with JavaScript"],
    analogy="Keep your corrected exam papers in a file. Before the next exam, you open the file and see the mistakes you made again and again.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Property", "A value that is calculated when we need it and not saved in the table.")],
    code=[("writer/services/rewriter.py", "def run_rewrite", 8, "One function for the full job", ["Fix, change the tone, ask Gemini or demo, save.", "The list of changes is saved as JSON."]),
          (V, "def rewrite_draft", 6, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("writer/static/writer/copy.js", 'button.addEventListener', 8, "The Copy button", ["`clipboard` puts the text in the copy memory of the computer.", "If the browser says no, the button tells the user what to do."])],
    run=RUN, open=URL + "rewrite/",
    build=["Create the `Rewrite` model and migrate.", "Write `services/rewriter.py`.", "Make the `rewrite_draft` view save and redirect.", "Add list, detail and delete pages.", "Add the Copy button and a History link."],
    expected=["After a rewrite you go to a saved result page", "History lists every rewrite with its tone", "Copy text puts the new text on the clipboard"],
    mistakes=[("`no such table: writer_rewrite`", "Run `makemigrations` and `migrate`."),
              ("Results of all users are visible", "Use `request.user.rewrites`, not `Rewrite.objects.all()`."),
              ("Copy does not work", "Browsers allow it only on `localhost`, `127.0.0.1` or HTTPS pages.")],
    task=["Create a Rewrite model that stores the old text, new text and changes.", "Save every rewrite automatically.", "Create a history page and a result page.", "Add a button that copies the new text."],
    done=["Two rewrites appear in the history", "Another user cannot open your result"],
    extra="Add a button that saves the new text back into the draft.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we save a copy of the original text?", "The draft can change later, but the result must show the old words."),
          ("Why use select_related in the history?", "To avoid a separate query for each row.")])
code, LESSON = part(code, LESSON)
