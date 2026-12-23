from text import K

def code(o):
    K.views7(o)
    K.page(o, "skill_list.html", "Skills", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Skills to teach and learn</h1>
</div>

<div class="row g-3">
  {% for skill in skills %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body">
        <h2 class="h5 mb-1">{{ skill.name }}</h2>
        <p class="text-secondary mb-2">{{ skill.get_category_display }}</p>
        <p>{{ skill.description|truncatewords:14 }}</p>
        <a href="{% url 'skill_detail' skill.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No skills found.</p>
  {% endfor %}
</div>''')
    K.page(o, "skill_detail.html", "{{ skill.name }}", '''
<a href="{% url 'skill_list' %}">Back to skills</a>
<div class="card mt-3">
  <div class="card-body">
    <h1 class="h3">{{ skill.name }}</h1>
    <p class="text-secondary">{{ skill.get_category_display }}</p>
    {{ skill.description|linebreaks }}
    {% if skill.first_session %}
    <p><strong>First session:</strong> {{ skill.first_session }}</p>
    {% endif %}
    <!-- buttons -->
  </div>
</div>''')

LESSON = K.L7(
    code=[(K.V, "def skill_list", 8, "Two database views", ["`objects.all()` reads every skill.", "`get_object_or_404` finds one skill or shows a 404."]),
          (K.U, 'path("skills/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          (K.T + "skill_list.html", "{% for skill", 9, "Show each skill", ["`get_category_display` shows the readable name.", "`{% url %}` builds the link with the skill's number."])],
    expected=["`/skills/` shows 16 skill cards from A to Z", "Read more opens the full skill", "`/skills/999/` shows Page not found"])
