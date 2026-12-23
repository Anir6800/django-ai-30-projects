from text import K

def code(o):
    K.views7(o)
    K.page(o, "entry_list.html", "Journal", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Journal</h1>
</div>

{% for entry in entries %}
<div class="card mb-3">
  <div class="card-body">
    <span class="badge mood mood-{{ entry.mood }}">{{ entry.get_mood_display }}</span>
    <h2 class="h6 mb-1">{{ entry.date|date:"l, d M Y" }}</h2>
    <p class="small text-secondary mb-2">{{ entry.feeling_names|join:", " }}</p>
    <p class="mb-2">{{ entry.text|truncatewords:18 }}</p>
    <a href="{% url 'entry_detail' entry.pk %}">Open</a>
  </div>
</div>
{% empty %}
<p>No entries found.</p>
{% endfor %}''')
    K.page(o, "entry_detail.html", "Entry", '''
<a href="{% url 'entry_list' %}">Back to the journal</a>
<div class="card mt-3">
  <div class="card-body">
    <span class="badge mood mood-{{ entry.mood }}">{{ entry.get_mood_display }}</span>
    <h1 class="h3">{{ entry.date|date:"l, d M Y" }}</h1>
    <p class="text-secondary">{{ entry.feeling_names|join:", " }}</p>
    {{ entry.text|linebreaks }}
    <!-- buttons -->
  </div>
</div>''')
    o.append("journal/static/journal/style.css", '''
/* Calm colours for the moods. No red: a low mood is not a mistake. */
.mood { margin-bottom: 0.5rem; color: #1e293b; border: 1px solid #cbd5e1; }
.mood-1 { background: #ddd6fe; }
.mood-2 { background: #e0e7ff; }
.mood-3 { background: #f1f5f9; }
.mood-4 { background: #d9f2e6; }
.mood-5 { background: #b8e8d0; }
''')

LESSON = K.L7(
    goal="Read entries from the database and show them on a journal page and a page for one entry.",
    code=[(K.V, "def entry_list", 8, "Two database views", ["`objects.all()` reads every entry, newest date first.", "`get_object_or_404` finds one entry or shows a 404."]),
          (K.U, 'path("entries/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          (K.T + "entry_list.html", "{% for entry", 9, "Show each entry", ["`get_mood_display` shows the name, not the number.", "`truncatewords:18` shows only the start."])],
    expected=["`/entries/` shows eight sample entries", "Open shows the full text of one entry", "`/entries/999/` shows Page not found"],
    extra="Show the total number of entries beside the heading.")
