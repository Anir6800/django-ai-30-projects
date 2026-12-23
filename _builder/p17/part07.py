from text import K

def code(o):
    K.views7(o)
    K.page(o, "exercise_list.html", "Exercises", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Exercises</h1>
</div>

<div class="row g-3">
  {% for exercise in exercises %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body">
        <h2 class="h5 mb-1">{{ exercise.name }}</h2>
        <p class="text-secondary mb-2">{{ exercise.get_muscle_display }}</p>
        {% include "fitness/_badges.html" %}
        <p>{{ exercise.how_to|truncatewords:12 }}</p>
        <a href="{% url 'exercise_detail' exercise.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No exercises found.</p>
  {% endfor %}
</div>''')
    o.write(K.T + "_badges.html", '''
<p class="mb-2">
  <span class="badge text-bg-light border">{{ exercise.get_level_display }}</span>
  <span class="badge text-bg-light border">{{ exercise.get_equipment_display }}</span>
  <span class="badge text-bg-light border">{{ exercise.minutes }} min</span>
  {% if exercise.low_impact %}<span class="badge text-bg-success">Low impact</span>
  {% else %}<span class="badge text-bg-warning">With jumping</span>{% endif %}
</p>
''')
    K.page(o, "exercise_detail.html", "{{ exercise.name }}", '''
<a href="{% url 'exercise_list' %}">Back to exercises</a>
<div class="card mt-3">
  <div class="card-body">
    <h1 class="h3">{{ exercise.name }}</h1>
    <p class="text-secondary">{{ exercise.get_muscle_display }}</p>
    {% include "fitness/_badges.html" %}
    {{ exercise.how_to|linebreaks }}
    {% if exercise.avoid_for %}
    <p><strong>Leave it out if this is sore or injured:</strong> {{ exercise.limit_names|join:", " }}</p>
    {% endif %}
    <p class="text-secondary">Move slowly, keep breathing, and stop if you feel pain.</p>
    <!-- buttons -->
  </div>
</div>''')

LESSON = K.L7(
    code=[(K.V, "def exercise_list", 8, "Two database views", ["`objects.all()` reads every exercise.", "`get_object_or_404` finds one exercise or shows a 404."]),
          (K.U, 'path("exercises/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          (K.T + "exercise_list.html", "{% for exercise", 10, "Show each exercise", ["`{% include %}` puts in the small badges file.", "`truncatewords:12` shows only the start of the text."])],
    expected=["`/exercises/` shows 32 exercise cards from A to Z", "Read more opens the full exercise", "`/exercises/999/` shows Page not found"])
