import kit
from kit import F, T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.write("news/services/__init__.py", "")
    o.write("news/services/rss.py", '''
"""Reads stories from the text of an RSS feed. It never opens the internet."""
import html
import xml.etree.ElementTree as ET

from django.utils.html import strip_tags

MAX_ITEMS = 10
MIN_WORDS = 20


class FeedError(Exception):
    """A problem we can explain to the user."""


def read_feed(text):
    """Returns a list of stories: title, source name and text."""
    # DOCTYPE and ENTITY can make a small file grow very big, so we refuse them.
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise FeedError("This feed contains a DOCTYPE, which we do not accept.")
    try:
        root = ET.fromstring(text.strip())
    except (ET.ParseError, ValueError, LookupError) as error:
        raise FeedError("This is not correct XML. Copy the full text of the feed.") from error
    source = clean(root.findtext("channel/title", "")) or "RSS feed"
    stories = []
    for item in root.findall("channel/item")[:MAX_ITEMS]:
        title = clean(item.findtext("title", ""))
        body = clean(item.findtext("description", ""))
        if title and len(body.split()) >= MIN_WORDS:
            stories.append({
                "title": title[:200], "source_name": source[:80], "text": body[:20000],
            })
    if not stories:
        raise FeedError(f"No story with {MIN_WORDS} or more words was found.")
    return stories


def clean(text):
    """Feeds often have HTML inside. We keep only the words."""
    return " ".join(html.unescape(strip_tags(html.unescape(text or ""))).split())
''')
    o.replace(F, "from .models import Article\n", "from .models import Article, Category\nfrom .services.rss import FeedError, read_feed\n")
    o.append(F, '''

class FeedForm(BootstrapMixin, forms.Form):
    category = forms.ModelChoiceField(Category.objects.all())
    feed = forms.CharField(
        label="RSS text", max_length=200000, widget=forms.Textarea(attrs={"rows": 12}),
        help_text="Open the feed in your browser, view the page source, and copy everything.",
    )

    def clean_feed(self):
        try:
            return read_feed(self.cleaned_data["feed"])
        except FeedError as error:
            raise forms.ValidationError(str(error))
''')
    o.replace(V, "import ArticleForm, SignUpForm\n", "import ArticleForm, FeedForm, SignUpForm\n")
    o.append(V, '''

@login_required
def article_import(request):
    form = FeedForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        category = form.cleaned_data["category"]
        added = 0
        for story in form.cleaned_data["feed"]:
            # The same story is not added two times for the same user.
            _, is_new = Article.objects.get_or_create(
                owner=request.user, title=story["title"], source_name=story["source_name"],
                defaults={"text": story["text"], "category": category},
            )
            added += is_new
        messages.success(request, f"New stories added: {added}.")
        return redirect("article_list")
    context = {
        "form": form, "heading": "Import stories from RSS", "button": "Import",
        "note": "Paste the text of an RSS feed. Stories are private and only for your own study.",
    }
    return render(request, "news/form.html", context)
''')
    o.replace(U, '''    path("articles/<int:pk>/",''', '''    path("articles/import/", views.article_import, name="article_import"),
    path("articles/<int:pk>/",''')
    kit.nav_block(o, "Import RSS", "article_import")
    o.write("samples/sample_feed.xml", '''
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Sample Campus Feed (made-up)</title>
    <link>https://example.com/</link>
    <description>Made-up stories for testing. No real people or events.</description>
    <item>
      <title>College library stays open until midnight in exam week</title>
      <description>&lt;p&gt;The college library will stay open until midnight during exam week. The library normally closes at 8 in the evening. The head librarian said that two security guards will work the extra hours. Students must show an identity card after 8. The reading hall has 220 seats. A student group asked for this change in October, and 480 students signed the request. The library will count the visitors and decide in January if the longer hours should continue.&lt;/p&gt;</description>
    </item>
    <item>
      <title>Disastrous canteen prices will ruin every student</title>
      <description>&lt;p&gt;Students are &lt;b&gt;furious&lt;/b&gt; about the shocking new canteen prices. A plate of rice now costs 45 rupees, up from 40 rupees. Everyone knows that the canteen never listens. Clearly, the greedy managers only want money. Sources say that prices will always go up from now on. The canteen manager said that the price of vegetables rose by 15 percent this year. The student council will meet the manager on Friday.&lt;/p&gt;</description>
    </item>
    <item>
      <title>Coding club collects old laptops</title>
      <description>The coding club collected 32 old laptops in two weeks. Members repaired 21 of them and installed a free operating system. The other laptops were used for spare parts. The club gave the repaired laptops to a school near the campus. Club president Imran Sample said that the most common problem was an old battery. The club will collect again in June.</description>
    </item>
    <item>
      <title>Holiday notice</title>
      <description>The office is closed on Friday.</description>
    </item>
  </channel>
</rss>
''')


LESSON = dict(
    title="Import stories from RSS text",
    goal="Read many stories at once from pasted RSS text, and handle strange or dangerous XML safely.",
    outcomes=["Read XML with Python", "Refuse dangerous input", "Create many rows without duplicates"],
    analogy="A newspaper bundle arrives with a rope around it. We first check that the bundle is safe. Then we open it, take out each paper, and throw away the empty pages.",
    concepts=[("RSS", "An XML list of new stories that many news sites publish."),
              ("XML", "Text with tags such as `<title>`. It looks like HTML, but with stricter rules."),
              ("strip_tags", "A Django tool that removes HTML tags and keeps the words.")],
    code=[("news/services/rss.py", "if \"<!DOCTYPE\"", 6, "Refuse dangerous XML", ["ENTITY can make a tiny file fill the memory.", "Wrong XML becomes a friendly error, not a crash."]),
          ("news/services/rss.py", "for item in root", 7, "Take each story", ["We read at most 10 items.", "Very short notices are skipped."]),
          ("news/views.py", "for story in form", 7, "Save without duplicates", ["`get_or_create` looks for the same title first.", "The owner is always the logged-in user."])],
    run=kit.RUN, open="http://127.0.0.1:8000/articles/import/",
    build=["Write `services/rss.py` with `read_feed`.", "Create `FeedForm`. Its clean method returns the stories.", "Write the `article_import` view and URL.", "Add Import RSS to the menu.", "Paste `samples/sample_feed.xml` and import it.", "We paste the text and do not download it. A server that opens any address given by a user can be misused."],
    expected=["The sample feed adds 3 stories", "The short Holiday notice is skipped", "Importing the same feed again adds 0 stories"],
    mistakes=[("`This is not correct XML`", "Copy the page source, not the nice page that the browser shows."),
              ("HTML tags are visible in the story", "Clean the text with `unescape` and `strip_tags`."),
              ("An Atom feed gives no stories", "Atom uses other tag names. This lesson reads only RSS 2.0.")],
    task=["Read title and description of every item.", "Refuse XML with a DOCTYPE.", "Save the stories for the logged-in user only.", "Skip very short and repeated stories."],
    done=["The sample feed adds 3 stories", "Wrong text shows an error beside the field"],
    extra="Also support Atom feeds, which use entry and summary tags.",
    quiz=[("What is RSS?", "An XML list of the newest stories of a website."),
          ("Why do we refuse ENTITY?", "It can make a small text grow very big and stop the server."),
          ("Why does our server not open any web address from a user?", "The user could make it open private addresses inside our network.")])
