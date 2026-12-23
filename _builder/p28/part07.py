import kit
from text import k

def code(o):
    kit.list_and_detail(k.ops(o), "Parking areas", '''
<h2 class="h5 mb-1">{{ area.name }}</h2>
<p class="text-secondary mb-2">{{ area.address }}</p>
<p class="mb-1">{{ area.car_slots }} car slots, {{ area.bike_slots }} bike slots</p>
<p class="mb-2"><strong>Rs {{ area.price_per_hour }}</strong> per hour</p>
''', '''
<h1 class="h3">{{ area.name }}</h1>
<p class="text-secondary">{{ area.address }}, Rs {{ area.price_per_hour }} per hour</p>
<h2 class="h6">Slots</h2>
<p>
  {% for slot in area.slots.all %}
  <span class="slot">{{ slot.name }}</span>
  {% endfor %}
</p>
<p class="small text-secondary">C is for cars and B is for bikes.</p>
''', "See parking areas", cols="col-md-6 col-lg-4", empty="No parking areas found.")
    k.ops(o).append("parking/static/parking/style.css", '''
.slot {
  display: inline-block;
  min-width: 48px;
  margin: 0 4px 8px 0;
  padding: 6px 8px;
  border: 1px solid #cbd5e1;
  border-radius: .5rem;
  text-align: center;
}
''')

LESSON = k.t(kit.lesson7(
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=[("parking/views.py", "def area_list", 8, "Two database views", ["`objects.all()` reads every parking area.", "`get_object_or_404` finds one area or shows a 404."]),
          ("parking/urls.py", 'path("areas/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("parking/templates/parking/area_detail.html", "{% for slot", 3, "Show the slots of one area", ["`area.slots` works because of `related_name=\"slots\"`.", "In a template we write `all` without brackets."])],
    expected=["`/areas/` shows 8 parking areas", "Read more shows every slot, such as C1 and B1", "`/areas/999/` shows Page not found"]))
