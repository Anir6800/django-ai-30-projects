import kit
from text import k

def code(o):
    kit.list_and_detail(k.ops(o), "Pets", '''
<h2 class="h5 mb-1">{{ pet.name }}</h2>
<p class="text-secondary mb-2">
  {{ pet.get_species_display }}{% if pet.breed %}, {{ pet.breed }}{% endif %}
</p>
<p class="mb-2">{{ pet.age }} old, {{ pet.weight }} kg</p>
''', '''
<h1 class="h3">{{ pet.name }}</h1>
<p class="text-secondary">{{ pet.get_species_display }}{% if pet.breed %}, {{ pet.breed }}{% endif %}</p>
<ul>
  <li>Age: {{ pet.age }}</li>
  <li>Birthday: {{ pet.birth_date|date:"d M Y" }}</li>
  <li>Weight: {{ pet.weight }} kg</li>
</ul>
{{ pet.notes|linebreaks }}
''', "See pets", cols="col-md-6 col-lg-4", empty="No pets found.")

LESSON = k.t(kit.lesson7(
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=[("pets/views.py", "def pet_list", 8, "Two database views", ["`objects.all()` reads every pet.", "`get_object_or_404` finds one pet or shows a 404."]),
          ("pets/urls.py", 'path("pets/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("pets/templates/pets/pet_list.html", "{% for pet", 12, "Show each pet", ["`get_species_display` shows the readable name of a choice.", "`pet.age` calls the property from Part 5."])],
    expected=["`/pets/` shows 6 pet cards", "Read more shows the birthday, weight and notes", "`/pets/999/` shows Page not found"]))
