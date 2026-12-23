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
