from common import RUN
from text import K

CITIES = '''# city | state | latitude | longitude | sample temperature | sample rain chance
CITIES = """
Bengaluru | Karnataka | 12.97 | 77.59 | 22 | 30
Chennai | Tamil Nadu | 13.08 | 80.27 | 34 | 10
Delhi | Delhi | 28.61 | 77.21 | 14 | 0
Guwahati | Assam | 26.14 | 91.74 | 24 | 70
Jaipur | Rajasthan | 26.91 | 75.79 | 38 | 0
Kolkata | West Bengal | 22.57 | 88.36 | 29 | 60
Mumbai | Maharashtra | 19.08 | 72.88 | 27 | 80
Shimla | Himachal Pradesh | 31.10 | 77.17 | 4 | 40
"""


class Command'''


def code(o):
    o = K.ops(o)
    M, V, F, S = "outfits/models.py", "outfits/views.py", "outfits/forms.py", "outfits/management/commands/seed_demo.py"
    o.append(M, '''

class City(models.Model):
    name = models.CharField(max_length=60, unique=True)
    state = models.CharField(max_length=60)
    latitude = models.FloatField()
    longitude = models.FloatField()
    sample_temperature = models.SmallIntegerField(help_text="Invented value for demo mode")
    sample_rain = models.PositiveSmallIntegerField(help_text="Invented chance of rain, 0 to 100")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "cities"

    def __str__(self):
        return self.name
''')
    o.migration("city")
    o.replace(S, "import ClothingItem\n", "import City, ClothingItem\n")
    o.replace(S, "class Command", CITIES)
    o.append(S, '''        for line in CITIES.strip().splitlines():
            name, state, latitude, longitude, temperature, rain = [x.strip() for x in line.split("|")]
            City.objects.get_or_create(name=name, defaults={
                "state": state, "latitude": latitude, "longitude": longitude,
                "sample_temperature": temperature, "sample_rain": rain,
            })
''')
    o.write("outfits/services/__init__.py", "")
    o.write("outfits/services/weather.py", '''
"""The weather for one city. Today we use sample values from our own database."""


def sample_weather(city):
    return {
        "city": city.name, "temperature": city.sample_temperature,
        "feels": city.sample_temperature, "rain": city.sample_rain, "source": "sample",
    }


def describe(weather):
    """Simple words for the numbers."""
    feels = weather["feels"]
    if feels >= 32:
        text = "Very hot. Wear light clothes and drink water."
    elif feels >= 26:
        text = "Warm. Light clothes are fine."
    elif feels >= 20:
        text = "Pleasant. One light layer is enough."
    elif feels >= 14:
        text = "Cool. Take a sweater."
    else:
        text = "Cold. Wear warm layers."
    if weather["rain"] >= 50:
        text += " Rain is likely, so take an umbrella."
    return text
''')
    o.replace(F, "import OCCASIONS, ClothingItem\n", "import OCCASIONS, City, ClothingItem\n")
    o.append(F, '''

class WeatherForm(BootstrapMixin, forms.Form):
    city = forms.ModelChoiceField(City.objects.all(), empty_label="Choose a city")
''')
    o.replace(V, "import ItemForm, SignUpForm\nfrom .models import ClothingItem\n", "import ItemForm, SignUpForm, WeatherForm\nfrom .models import ClothingItem\nfrom .services.weather import describe, sample_weather\n")
    o.append(V, '''

def weather(request):
    form = WeatherForm(request.GET or None)
    context = {"form": form}
    if form.is_valid():
        now = sample_weather(form.cleaned_data["city"])
        context.update(weather=now, advice=describe(now))
    return render(request, "outfits/weather.html", context)
''')
    o.urls("item_delete", 'path("weather/", views.weather, name="weather")')
    o.write("@T@weather.html", '''
{% extends "outfits/base.html" %}

{% block title %}Weather | Weather Wardrobe{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-7">
    <h1 class="h3">Weather</h1>
    <form method="get" class="card card-body mb-3">
      {% include "outfits/_fields.html" %}
      <button class="btn btn-brand" type="submit">Show weather</button>
    </form>
    {% if weather %}
      {% include "outfits/_weather.html" %}
      <p>{{ advice }}</p>
    {% endif %}
  </div>
</div>
{% endblock %}
''')
    o.write("@T@_weather.html", '''
<div class="card card-body mb-3">
  <div class="d-flex flex-wrap gap-4 align-items-center">
    <div><small class="text-secondary d-block">{{ weather.city }}</small>
      <strong class="fs-2">{{ weather.temperature }}&deg;C</strong></div>
    <div><small class="text-secondary d-block">Feels like</small>
      <strong class="fs-5">{{ weather.feels }}&deg;C</strong></div>
    <div><small class="text-secondary d-block">Chance of rain</small>
      <strong class="fs-5">{{ weather.rain }}%</strong></div>
    <span class="badge text-bg-light border ms-auto">Sample weather, not real</span>
  </div>
</div>
''')
    o.nav("About", "weather", "Weather")
    o.replace("outfits/admin.py", "import ClothingItem\n", "import City, ClothingItem\n")
    o.append("outfits/admin.py", '''

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ["name", "state", "sample_temperature", "sample_rain"]
''')


LESSON = K.lesson(
    title="Cities and sample weather",
    goal="Let the user choose a city, show sample weather for it and explain the numbers in simple words.",
    outcomes=["Store cities with latitude and longitude", "Build a form that reads its choices from the database", "Turn numbers into helpful advice"],
    analogy="A flight simulator lets a pilot practise without a real storm. Our sample weather does the same: we can test snow in Shimla and rain in Mumbai on the same day.",
    concepts=[("Latitude and longitude", "Two numbers that give the exact place of a city on the map."),
              ("ModelChoiceField", "A dropdown that is filled from a database table."),
              ("Sample data", "Invented values for learning. The page must say that they are not real.")],
    code=[("outfits/services/weather.py", "def sample_weather", 5, "One shape for the weather", ["Every weather source must return the same five names.", "`source` tells the page where the numbers come from."]),
          ("outfits/forms.py", "class WeatherForm", 2, "Choices from the database", ["A new city in the admin appears in the form.", "An unknown city is refused."]),
          ("outfits/views.py", "def weather", 7, "A form that uses GET", ["We only read data, so GET is right.", "The address `/weather/?city=1` can be shared."])],
    run=RUN, open="http://127.0.0.1:8000/weather/",
    build=["Create the `City` model and migrate.", "Add eight cities to `seed_demo.py` and run it again.", "Write `services/weather.py`.", "Create `WeatherForm` and the `weather` view.", "Create `weather.html` and `_weather.html`.", "Add Weather to the menu."],
    expected=["The dropdown shows eight cities", "Mumbai shows 27 degrees, 80% rain and an umbrella advice", "A badge says Sample weather, not real"],
    mistakes=[("The dropdown is empty", "Run `python manage.py seed_demo` again."),
              ("`UNIQUE constraint failed: outfits_city.name`", "Use `get_or_create`, not `create`, in the seed command."),
              ("The form shows errors before you choose", "Use `request.GET or None`, so an empty address is not checked.")],
    task=["Create a City model with name, state, latitude and longitude.", "Add sample temperature and rain for eight cities.", "Make a page where the user chooses a city.", "Show the weather with a short advice."],
    done=["Shimla shows a cold advice", "The page says clearly that the weather is a sample"],
    extra="Add your own town. Find its latitude and longitude on an online map.",
    quiz=[("Why does the weather form use GET?", "It only reads data and the link can be shared."),
          ("What do latitude and longitude tell us?", "The exact place of the city."),
          ("Why do we write Sample weather on the page?", "So nobody believes that the numbers are real.")])
