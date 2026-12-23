from common import lesson, nav
from text import P

T = "captions/templates/captions/"

def code(o):
    M, V = "captions/models.py", "captions/views.py"
    o.append(M, '''

class Suggestion(models.Model):
    SOURCES = [("demo", "Demo mode"), ("gemini", "Gemini AI")]

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="suggestions")
    mood = models.CharField(max_length=10, choices=MOODS)
    facts = models.JSONField(default=dict)
    captions = models.JSONField(default=list)
    hashtags = models.JSONField(default=list)
    source = models.CharField(max_length=10, choices=SOURCES, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Captions for {self.post.title}"
''')
    o.run("manage.py", "makemigrations", "captions", "-n", "suggestion")
    o.write("captions/services/suggestions.py", '''
"""Makes one full set of suggestions and saves it."""
from captions.models import Suggestion

from .ai import suggest
from .photo_facts import read_photo
from .photos import open_photo


def make_suggestion(post):
    with post.photo.open("rb") as file:
        facts = read_photo(open_photo(file))
    captions, hashtags, source = suggest(post, facts)
    return Suggestion.objects.create(
        post=post, mood=post.mood, facts=facts,
        captions=captions, hashtags=hashtags, source=source,
    )


def use_caption(suggestion, number):
    """Copies caption 0, 1 or 2 and the hashtags into the post."""
    post = suggestion.post
    post.caption = suggestion.captions[number]
    post.hashtags = " ".join(suggestion.hashtags)
    post.save(update_fields=["caption", "hashtags"])
    return post
''')
    text = (o.root / V).read_text()
    start = text.index('    with post.photo.open("rb") as file:')
    o.replace(V, text[start:], '''    suggestion = make_suggestion(post)
    return redirect("suggestion_detail", pk=suggestion.pk)


@login_required
def suggestion_list(request):
    suggestions = Suggestion.objects.filter(post__owner=request.user).select_related("post")
    return render(request, "captions/suggestion_list.html", {"suggestions": suggestions})


@login_required
def suggestion_detail(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, post__owner=request.user)
    context = {"post": suggestion.post, "result": suggestion}
    return render(request, "captions/suggestion.html", context)


@login_required
@require_POST
def suggestion_use(request, pk, number):
    suggestion = get_object_or_404(Suggestion, pk=pk, post__owner=request.user)
    if number >= len(suggestion.captions):
        raise Http404
    post = use_caption(suggestion, number)
    messages.success(request, "Caption saved. You can still edit it.")
    return redirect("post_detail", pk=post.pk)


@login_required
def suggestion_delete(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, post__owner=request.user)
    if request.method == "POST":
        suggestion.delete()
        messages.success(request, "Suggestion deleted.")
        return redirect("suggestion_list")
    return render(request, "captions/confirm_delete.html", {"object": suggestion})
''')
    o.replace(V, "import Post\nfrom .services.ai import suggest\nfrom .services.photo_facts import read_photo\nfrom .services.photos import open_photo\n", "import Post, Suggestion\nfrom .services.suggestions import make_suggestion, use_caption\n")
    o.replace("captions/urls.py", '''name="post_suggest"),
''', '''name="post_suggest"),
    path("history/", views.suggestion_list, name="suggestion_list"),
    path("history/<int:pk>/", views.suggestion_detail, name="suggestion_detail"),
    path("history/<int:pk>/use/<int:number>/", views.suggestion_use, name="suggestion_use"),
    path("history/<int:pk>/delete/", views.suggestion_delete, name="suggestion_delete"),
''')
    S = T + "suggestion.html"
    o.replace(S, '''      <p class="lead mb-0 caption">{{ caption }}</p>
''', '''      <p class="lead caption">{{ caption }}</p>
      <form method="post" action="{% url 'suggestion_use' result.pk forloop.counter0 %}">
        {% csrf_token %}
        <button class="btn btn-outline-primary btn-sm" type="submit">Use this caption</button>
      </form>
''')
    o.replace(S, '''      <p class="hashtags mb-0">{{ result.hashtags|join:" " }}</p>
    </div>
''', '''      <p class="hashtags mb-0">{{ result.hashtags|join:" " }}</p>
    </div>
    <a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'suggestion_delete' result.pk %}">Delete</a>
''')
    o.write(T + "suggestion_list.html", '''
{% extends "captions/base.html" %}

{% block title %}History | Caption Maker{% endblock %}

{% block content %}
<h1 class="h3">My history</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Post</th><th>Mood</th><th>First caption</th><th></th></tr></thead>
    <tbody>
      {% for suggestion in suggestions %}
      <tr>
        <td>{{ suggestion.created_at|date:"d M Y" }}</td>
        <td>{{ suggestion.post.title }}</td>
        <td>{{ suggestion.get_mood_display }}</td>
        <td>{{ suggestion.captions.0|truncatewords:10 }}</td>
        <td><a href="{% url 'suggestion_detail' suggestion.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No suggestions yet. Open one of your posts with a photo and choose Suggest captions.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    D = T + "post_detail.html"
    o.replace(D, '''    <p class="lead">{{ post.caption|default:"No caption yet" }}</p>
    <p class="hashtags">{{ post.hashtags }}</p>
''', '''    <div id="post-text">
      <p class="lead">{{ post.caption|default:"No caption yet" }}</p>
      <p class="hashtags">{{ post.hashtags }}</p>
    </div>
    {% if post.caption %}
    <p><button class="btn btn-outline-primary btn-sm" id="copy-button" type="button">Copy text</button></p>
    {% endif %}
''')
    o.replace(D, '''{% extends "captions/base.html" %}
''', '''{% extends "captions/base.html" %}
{% load static %}
''')
    o.append(D, '''
{% block scripts %}<script src="{% static 'captions/copy.js' %}"></script>{% endblock %}
''')
    o.write("captions/static/captions/copy.js", '''
// Copies the caption and hashtags, so the user can paste them in another app.
const copyButton = document.getElementById("copy-button");

if (copyButton) {
  copyButton.addEventListener("click", async () => {
    const text = document.getElementById("post-text").innerText;
    try {
      await navigator.clipboard.writeText(text);
      copyButton.textContent = "Copied";
    } catch (error) {
      copyButton.textContent = "Please select and copy the text yourself";
    }
  });
}
''')
    nav(o, P, "History", "suggestion_list")
    o.replace("captions/admin.py", "import Post, Topic", "import Post, Suggestion, Topic")
    o.append("captions/admin.py", '''

@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ["post", "mood", "source", "created_at"]
    list_filter = ["source", "mood"]
''')

LESSON = lesson(
    title="Save suggestions and use a caption",
    goal="Save every set of suggestions, and let the user choose one caption and copy it.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Copy text with a little JavaScript"],
    analogy="A photographer shows you three prints. You choose one for the frame, but he keeps the other two in your file, so you can change your mind later.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Clipboard", "The place where copied text waits until you paste it.")],
    code=[("captions/services/suggestions.py", "def make_suggestion", 8, "One function for the full job", ["Read the photo, get captions, save.", "The mood is saved too, because the post can change later."]),
          ("captions/services/suggestions.py", "def use_caption", 7, "Copy the choice into the post", ["`number` is 0, 1 or 2.", "`update_fields` saves only the two changed columns."]),
          ("captions/static/captions/copy.js", "if (copyButton)", 11, "The copy button", ["`writeText` puts the text on the clipboard.", "If the browser does not allow it, the button tells the user."])],
    open="http://127.0.0.1:8000/posts/",
    build=["Create the `Suggestion` model and migrate.", "Write `services/suggestions.py`.", "Make the `post_suggest` view save and redirect.", "Add list, detail, use and delete views.", "Add the Use this caption buttons.", "Write `copy.js` for the Copy text button."],
    expected=["After Suggest captions you go to a saved page", "Use this caption fills the post, and you can still edit it", "History lists every set of suggestions"],
    mistakes=[("`no such table: captions_suggestion`", "Run `makemigrations` and `migrate`."),
              ("Copy does not work on another computer", "Browsers allow copying only on `https` or on your own computer."),
              ("Results of all users are visible", "Filter with `post__owner=request.user`.")],
    task=["Create a Suggestion model that stores captions and hashtags.", "Save every set of suggestions automatically.", "Add a button that puts one caption into the post.", "Create a history page.", "Add a Copy text button."],
    done=["Two sets of suggestions appear in the history", "Another user cannot open your suggestion"],
    extra="Mark the caption that is used now with a small badge on the suggestion page.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we check the caption number in the view?", "Someone can type any number in the address."),
          ("What happens to the suggestions when a post is deleted?", "They are deleted too, because of CASCADE.")])
