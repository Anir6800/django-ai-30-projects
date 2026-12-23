from text import K

def code(o):
    K.views7(o)
    K.page(o, "idea_list.html", "Ideas", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Project ideas</h1>
</div>

<div class="row g-3">
  {% for idea in ideas %}
  <div class="col-md-6">
    <div class="card h-100">
      <div class="card-body">
        <h2 class="h5 mb-1">{{ idea.title }}</h2>
        <p class="text-secondary mb-2">{{ idea.get_topic_display }}</p>
        <p>{{ idea.summary|truncatewords:16 }}</p>
        <a href="{% url 'idea_detail' idea.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No ideas found.</p>
  {% endfor %}
</div>''')
    K.page(o, "idea_detail.html", "{{ idea.title }}", '''
<a href="{% url 'idea_list' %}">Back to ideas</a>
<div class="card mt-3">
  <div class="card-body">
    <h1 class="h3">{{ idea.title }}</h1>
    <p class="text-secondary">
      {{ idea.get_topic_display }} | Added {{ idea.created_at|date:"d M Y" }}
    </p>
    {{ idea.summary|linebreaks }}
    <h2 class="h6">Skills needed</h2>
    <p>
      {% for skill in idea.skills.all %}
        <span class="badge text-bg-light border">{{ skill }}</span>
      {% endfor %}
    </p>
    <!-- buttons -->
  </div>
</div>''')

LESSON = K.L7(
    goal="Read ideas from the database and show them on a list page and a detail page.",
    code=[(K.V, "def idea_list", 8, "Two database views", ["`objects.all()` reads every idea.", "`get_object_or_404` finds one idea or shows a 404."]),
          (K.U, 'path("ideas/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          (K.T + "idea_detail.html", "{% for skill", 3, "Show the skills of one idea", ["`idea.skills.all` reads the connected skills.", "Each skill becomes one small badge."])],
    expected=["`/ideas/` shows six idea cards", "Read more opens the full idea with its skills", "`/ideas/999/` shows Page not found"])
