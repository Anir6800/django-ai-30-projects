"""The weather for one city: live from Open-Meteo, or sample values from our database."""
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
