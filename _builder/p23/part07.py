import kit
from text import k

def code(o):
    kit.list_and_detail(k.ops(o), "Service providers", '''
<h2 class="h5 mb-1">{{ provider.name }}</h2>
<p class="text-secondary mb-2">
  {{ provider.get_category_display }}, {{ provider.area.name }}
</p>
<p>{{ provider.about|truncatewords:12 }}</p>
<p class="mb-2"><strong>Rs {{ provider.rate }}</strong> per hour</p>
''', '''
<h1 class="h3">{{ provider.name }}</h1>
<p class="text-secondary">{{ provider.get_category_display }} in {{ provider.area }}</p>
{{ provider.about|linebreaks }}
<ul>
  <li>Price: Rs {{ provider.rate }} per hour</li>
  <li>Experience: {{ provider.experience }} year{{ provider.experience|pluralize }}</li>
  <li>Phone: shown after an accepted booking</li>
</ul>
''', "See providers", cols="col-md-6 col-lg-4", empty="No providers found.")

LESSON = k.t(kit.lesson7(
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=[("services_app/views.py", "def provider_list", 8, "Two database views", ["`objects.all()` reads every provider.", "`get_object_or_404` finds one provider or shows a 404."]),
          ("services_app/urls.py", 'path("providers/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("services_app/templates/services_app/provider_list.html", "{% for provider", 14, "Show each provider", ["`get_category_display` shows the readable name of a choice.", "`provider.area.name` follows the link to the Area table."])],
    expected=["`/providers/` shows 24 provider cards", "Read more shows price and experience, but not the phone number", "`/providers/999/` shows Page not found"]))
