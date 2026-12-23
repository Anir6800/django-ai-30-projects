from common import AI_HEAD, ASK_TEXT, PRIVACY_STEP, RUN, env
from text import K


def code(o):
    o = K.ops(o)
    V, F, W = "outfits/views.py", "outfits/forms.py", "outfits/services/weather.py"
    env(o)
    o.replace(W, '''"""The weather for one city. Today we use sample values from our own database."""
''', '''"""The weather for one city: live from Open-Meteo, or sample values from our database."""
import logging

import requests

logger = logging.getLogger(__name__)
API_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(city, source="live"):
    """If the live weather does not work, we use the sample and say so."""
    if source == "live":
        try:
            return live_weather(city)
        except (requests.RequestException, ValueError, LookupError, TypeError) as error:
            logger.warning("Open-Meteo failed: %s", type(error).__name__)
            return {**sample_weather(city), "note": "Live weather did not answer."}
    return sample_weather(city)


def live_weather(city):
    response = requests.get(API_URL, timeout=10, params={
        "latitude": city.latitude, "longitude": city.longitude,
        "current": "temperature_2m,apparent_temperature",
        "daily": "precipitation_probability_max", "timezone": "auto", "forecast_days": 1,
    })
    response.raise_for_status()
    data = response.json()
    return {
        "city": city.name, "temperature": round(data["current"]["temperature_2m"]),
        "feels": round(data["current"]["apparent_temperature"]),
        "rain": round(data["daily"]["precipitation_probability_max"][0]), "source": "live",
    }
''')
    o.write("outfits/services/ai.py", '''
"""A short style tip for the best outfit, from Gemini or from our own rules."""
import logging

''' + AI_HEAD + '''

def get_tip(outfits, weather, occasion):
    """Returns (tip, source). Source is "gemini" or "demo"."""
    if not outfits:
        return "", "demo"
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(outfits[0], weather, occasion)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_tip(outfits[0], weather), "demo"


def build_prompt(outfit, weather, occasion):
    # We send clothes and weather only. The user's name and city stay on our server.
    return (
        "You are a friendly style helper for students in India.\\n"
        f"Weather: feels like {weather['feels']} degrees, rain {weather['rain']}%\\n"
        f"Occasion: {occasion}\\n"
        f"Outfit: {', '.join(item['name'] for item in outfit['items'])}\\n"
        "Give one practical style tip in 2 short sentences. "
        "Do not comment on body shape. Use simple English and plain text, no Markdown."
    )
''' + ASK_TEXT + '''

def demo_tip(outfit, weather):
    first = f"Start with the {outfit['items'][0]['name']}."
    if weather["rain"] >= 50:
        return f"{first} Keep a dry pair of socks in your bag."
    if weather["feels"] >= 30:
        return f"{first} Carry a water bottle and stay in the shade."
    if weather["feels"] < 14:
        return f"{first} Take off one layer when you are indoors."
    return f"{first} Roll up the sleeves if it gets warm."
''')
    o.replace(F, '''empty_label="Choose a city")
''', '''empty_label="Choose a city")
    source = forms.ChoiceField(
        choices=[("live", "Live weather (Open-Meteo)"), ("sample", "Sample weather (demo)")],
        label="Weather",
    )
''')
    o.replace(V, "from .services.weather import describe, sample_weather\n", "from .services.weather import describe, get_weather\n")
    o.replace(V, "from .services.stylist import", "from .services.ai import get_tip\nfrom .services.stylist import")
    o.replace(V, '''        now = sample_weather(form.cleaned_data["city"])
''', '''        now = get_weather(**form.cleaned_data)
''')
    o.replace(V, '''        now = sample_weather(data["city"])
        context["weather"] = now
        context["outfits"] = make_outfits(items, now, data["occasion"])
''', '''        now = get_weather(data["city"], data["source"])
        outfits = make_outfits(items, now, data["occasion"])
        tip, tip_source = get_tip(outfits, now, data["occasion"])
        context.update(weather=now, outfits=outfits, tip=tip, tip_source=tip_source)
''')
    o.replace("@T@_weather.html", '''    <span class="badge text-bg-light border ms-auto">Sample weather, not real</span>
  </div>
''', '''    {% if weather.source == "live" %}
    <a class="badge text-bg-light border ms-auto" href="https://open-meteo.com/">Weather data by Open-Meteo.com</a>
    {% else %}
    <span class="badge text-bg-light border ms-auto">Sample weather, not real</span>
    {% endif %}
  </div>
  {% if weather.note %}<p class="text-danger small mb-0 mt-2">{{ weather.note }} You see sample weather.</p>{% endif %}
''')
    o.replace("@T@_result.html", '''{% include "outfits/_weather.html" %}
''', '''{% include "outfits/_weather.html" %}
{% if tip %}
<div class="card card-body mb-3 border-2">
  <h2 class="h6">
    Style tip for outfit 1
    <span class="badge text-bg-light border">
      {% if tip_source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span>
  </h2>
  <p class="mb-0">{{ tip }}</p>
</div>
{% endif %}
''')


LESSON = K.lesson(
    title="Live weather and a Gemini style tip",
    goal="Read today's weather from Open-Meteo, ask Gemini for a style tip, and keep the app working without both.",
    outcomes=["Call a free weather API", "Keep an API key secret in .env", "Handle errors with a fallback"],
    analogy="You call a friend in Shimla and ask about the cold. If she does not answer, you look at last year's diary and say: this is only a guess. Our app does the same with sample weather.",
    concepts=[("Weather API", "Open-Meteo gives weather for any place. It is free without a key for non-commercial use."),
              ("API key", "Gemini needs a key. It is like a password, so never put it in code or on GitHub."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("outfits/services/weather.py", "def get_weather", 9, "Live, then sample", ["The user can choose sample weather for a class demo.", "Any network or answer problem gives sample weather with a clear note."]),
          ("outfits/services/weather.py", "def live_weather", 8, "Ask for one city", ["We send only the place, no user data.", "`apparent_temperature` is the feels-like temperature.", "`timeout` stops us from waiting forever."]),
          ("outfits/services/ai.py", "def build_prompt", 11, "A clear prompt", ["Our program chooses the clothes. Gemini only writes the tip.", "Name and city are not sent."])],
    run=RUN, open="http://127.0.0.1:8000/wear/",
    build=["Install `requests` and `python-dotenv`, and load `.env` in settings.", "Add `live_weather` and `get_weather`. No key is needed.", "Add the Weather dropdown to `WeatherForm`.", "Optional: get a free Gemini key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=` in `.env`.", "Write `services/ai.py` and show the tip.", "Show the link to Open-Meteo beside live data.", PRIVACY_STEP],
    expected=["Live weather shows a Weather data by Open-Meteo.com badge", "Sample weather shows Sample weather, not real", "Without a Gemini key the tip has a Demo mode badge"],
    mistakes=[("Live weather did not answer", "Check your internet. Some college networks block outside services."),
              ("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
    task=["Read the live weather for the chosen city.", "Use sample weather when the internet does not work.", "Ask Gemini for a short style tip.", "Show on the page where each answer comes from."],
    done=["The page works without a key and without internet", ".env is listed in .gitignore", "The source of the weather is always visible"],
    extra="Read the wind speed too and warn when it is above 40 km/h.",
    quiz=[("Does Open-Meteo need a key?", "No, not for small non-commercial projects."),
          ("What happens when the live weather fails?", "The app shows sample weather and says so."),
          ("Who chooses the clothes, our program or the AI?", "Our program. The AI only writes the tip.")])
