import kit
from text import k

def code(o):
    kit.list_and_detail(k.ops(o), "Places to visit", '''
<h2 class="h5 mb-1">{{ place.name }}</h2>
<p class="text-secondary">{{ place.city }}: {{ place.get_interest_display }}</p>
<p>{{ place.about|truncatewords:14 }}</p>
<p class="small mb-2">
  {% if place.ticket %}Rs {{ place.ticket }}{% else %}Free{% endif %},
  {{ place.visit_minutes }} minutes
</p>
''', '''
<h1 class="h3">{{ place.name }}</h1>
<p class="text-secondary">{{ place.city }} | {{ place.get_interest_display }}</p>
{{ place.about|linebreaks }}
<ul>
  <li>Ticket: {% if place.ticket %}Rs {{ place.ticket }}{% else %}Free{% endif %}</li>
  <li>Open: {{ place.opens|time:"h:i A" }} to {{ place.closes|time:"h:i A" }}</li>
  <li>Usual visit: {{ place.visit_minutes }} minutes</li>
</ul>
<p class="small text-secondary">Prices and timings are approximate. Check them before you travel.</p>
''', "Browse places", cols="col-md-6 col-lg-4", empty="No places found.")

LESSON = k.t(kit.lesson7(
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=[("travel/views.py", "def place_list", 8, "Two database views", ["`objects.all()` reads every place.", "`get_object_or_404` finds one place or shows a 404."]),
          ("travel/urls.py", 'path("places/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("travel/templates/travel/place_list.html", "{% for place", 13, "Show each place", ["`get_interest_display` shows the readable name of a choice.", "`{% if %}` prints Free when the ticket is 0."])],
    expected=["`/places/` shows 24 place cards", "Read more opens the full page with timings", "`/places/999/` shows Page not found"]))
