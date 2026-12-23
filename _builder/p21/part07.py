import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.list_and_detail(o, "Blood donors", '''
<span class="blood float-end">{{ donor.blood_group }}</span>
<h2 class="h5 mb-1">{{ donor.short_name }}</h2>
<p class="text-secondary mb-2">{{ donor.area }}</p>
''', '''
<span class="blood float-end">{{ donor.blood_group }}</span>
<h1 class="h3">{{ donor.short_name }}</h1>
<p class="text-secondary">{{ donor.area }}</p>
<ul>
  <li>Last donation: {{ donor.last_donation|date:"d M Y"|default:"Not given" }}</li>
  <li>Phone: hidden until the donor accepts a request</li>
</ul>
{% include "donors/_emergency.html" %}
''', "See donors", cols="col-md-6 col-lg-4", empty="No donors found.")
    o.write("@T@_emergency.html", '''
<div class="alert alert-warning small">
  <strong>Emergency?</strong> Call 108 or 112 and contact the hospital's blood bank first.
  The blood bank checks every donor and always makes the final decision.
</div>
''')
    o.append("donors/static/donors/style.css", '''
.blood { background: var(--brand); color: white; font-weight: bold; padding: .25rem .6rem; border-radius: .5rem; }
''')

LESSON = k.t(kit.lesson7(
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    code=[("donors/views.py", "def donor_list", 8, "Two database views", ["`objects.all()` reads every donor.", "`get_object_or_404` finds one donor or shows a 404."]),
          ("donors/urls.py", 'path("donors/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("donors/templates/donors/donor_list.html", "{% for donor", 9, "Show each donor", ["We print `short_name`, not the full name.", "The phone number is never in this page."])],
    expected=["`/donors/` shows 24 donor cards with blood group", "Read more shows the area but not the phone number", "`/donors/999/` shows Page not found"],
    build=["Write `donor_list` and `donor_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `donor_list.html` and `donor_detail.html`.", "Write the emergency note in `_emergency.html`.", "Add a Donors link to the menu."]))
