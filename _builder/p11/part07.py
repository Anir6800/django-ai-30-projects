from common import lesson, nav
from text import P

T = "captions/templates/captions/"

def code(o):
    V = "captions/views.py"
    o.replace(V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import Post\n")
    o.append(V, '''

def post_list(request):
    posts = Post.objects.select_related("topic")
    return render(request, "captions/post_list.html", {"posts": posts})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "captions/post_detail.html", {"post": post})
''')
    o.replace("captions/urls.py", '''name="about"),
''', '''name="about"),
    path("posts/", views.post_list, name="post_list"),
    path("posts/<int:pk>/", views.post_detail, name="post_detail"),
''')
    o.write(T + "post_list.html", '''
{% extends "captions/base.html" %}

{% block title %}Posts | Caption Maker{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Posts</h1>
</div>

<div class="row g-3">
  {% for post in posts %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body">
        <span class="badge text-bg-light border">{{ post.topic }}</span>
        <span class="badge text-bg-light border">{{ post.get_mood_display }}</span>
        <h2 class="h5 mt-2 mb-1">{{ post.title }}</h2>
        <p class="mb-1">{{ post.caption|default:"No caption yet"|truncatewords:14 }}</p>
        <p class="small hashtags">{{ post.hashtags }}</p>
        <a href="{% url 'post_detail' post.pk %}">Open</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No posts found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "post_detail.html", '''
{% extends "captions/base.html" %}

{% block title %}{{ post.title }} | Caption Maker{% endblock %}

{% block content %}
<a href="{% url 'post_list' %}">Back to posts</a>
<div class="card mt-3">
  <div class="card-body">
    <h1 class="h3">{{ post.title }}</h1>
    <p class="text-secondary">
      {{ post.topic }} | {{ post.get_mood_display }} | {{ post.created_at|date:"d M Y" }}
    </p>
    <p class="lead">{{ post.caption|default:"No caption yet" }}</p>
    <p class="hashtags">{{ post.hashtags }}</p>
  </div>
</div>
{% endblock %}
''')
    o.append("captions/static/captions/style.css", "\n.hashtags { color: var(--brand); overflow-wrap: anywhere; }\n")
    nav(o, P, "Posts", "post_list", login=False)
    o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url 'post_list' %}">See sample posts''')

LESSON = lesson(
    title="List and detail pages",
    goal="Read posts from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[("captions/views.py", "def post_list", 8, "Two database views", ["`select_related` reads each post and its topic in one query.", "`get_object_or_404` finds one post or shows a 404."]),
          ("captions/urls.py", 'path("posts/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("captions/templates/captions/post_list.html", "{{ post.title }}", 4, "Show each post", ["`default` prints a text when the caption is empty.", "`truncatewords:14` shows only the start.", "`{% url %}` builds the link with the post's number."])],
    open="http://127.0.0.1:8000/posts/",
    build=["Write `post_list` and `post_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `post_list.html` and `post_detail.html`.", "Add a Posts link to the menu."],
    expected=["`/posts/` shows seven post cards", "Open shows the full caption and hashtags", "`/posts/999/` shows Page not found"],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`NoReverseMatch`", "Pass the post number: `{% url 'post_detail' post.pk %}`."),
              ("`post_detail() got an unexpected keyword`", "The name in `<int:pk>` and in the function must match.")],
    task=["Create a page that lists all posts from the database.", "Create a detail page for one post.", "Show a 404 when the post does not exist.", "Add a Posts link to the menu."],
    done=["All sample posts are visible", "/posts/999/ shows a 404 page"],
    extra="Show the number of letters of the caption on the detail page.",
    quiz=[("What does select_related do?", "It reads the linked topic in the same query, so the page is faster."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("When is {% empty %} used?", "When the list in a for loop has no items.")])
