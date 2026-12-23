# Part 14: Live weather and a Gemini style tip

**Project:** Weather-Based Outfit Recommender | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Read today's weather from Open-Meteo, ask Gemini for a style tip, and keep the app working without both.

After this part you can:

- Call a free weather API
- Keep an API key secret in .env
- Handle errors with a fallback

## The idea in simple words

You call a friend in Shimla and ask about the cold. If she does not answer, you look at last year's diary and say: this is only a guess. Our app does the same with sample weather.

- **Weather API:** Open-Meteo gives weather for any place. It is free without a key for non-commercial use.
- **API key:** Gemini needs a key. It is like a password, so never put it in code or on GitHub.
- **Fallback:** A second plan that keeps the app working when the first one fails.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/wear/ in your browser.

## Build it yourself, step by step

1. Install `requests` and `python-dotenv`, and load `.env` in settings.
2. Add `live_weather` and `get_weather`. No key is needed.
3. Add the Weather dropdown to `WeatherForm`.
4. Optional: get a free Gemini key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=` in `.env`.
5. Write `services/ai.py` and show the tip.
6. Show the link to Open-Meteo beside live data.
7. Privacy: on the free plan, Google may use what you send to improve its products. Never send personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `outfits/forms.py` | changed |
| `outfits/services/ai.py` | new |
| `outfits/services/weather.py` | changed |
| `outfits/templates/outfits/_result.html` | changed |
| `outfits/templates/outfits/_weather.html` | changed |
| `outfits/views.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Live, then sample

`outfits/services/weather.py`

```python
def get_weather(city, source="live"):
    """If the live weather does not work, we use the sample and say so."""
    if source == "live":
        try:
            return live_weather(city)
        except (requests.RequestException, ValueError, LookupError, TypeError) as error:
            logger.warning("Open-Meteo failed: %s", type(error).__name__)
            return {**sample_weather(city), "note": "Live weather did not answer."}
    return sample_weather(city)
```

- The user can choose sample weather for a class demo.
- Any network or answer problem gives sample weather with a clear note.

### Ask for one city

`outfits/services/weather.py`

```python
def live_weather(city):
    response = requests.get(API_URL, timeout=10, params={
        "latitude": city.latitude, "longitude": city.longitude,
        "current": "temperature_2m,apparent_temperature",
        "daily": "precipitation_probability_max", "timezone": "auto", "forecast_days": 1,
    })
    response.raise_for_status()
    data = response.json()
```

- We send only the place, no user data.
- `apparent_temperature` is the feels-like temperature.
- `timeout` stops us from waiting forever.

### A clear prompt

`outfits/services/ai.py`

```python
def build_prompt(outfit, weather, occasion):
    # We send clothes and weather only. The user's name and city stay on our server.
    return (
        "You are a friendly style helper for students in India.\n"
        f"Weather: feels like {weather['feels']} degrees, rain {weather['rain']}%\n"
        f"Occasion: {occasion}\n"
        f"Outfit: {', '.join(item['name'] for item in outfit['items'])}\n"
        "Give one practical style tip in 2 short sentences. "
        "Do not comment on body shape. Use simple English and plain text, no Markdown."
    )
```

- Our program chooses the clothes. Gemini only writes the tip.
- Name and city are not sent.

## Expected output

- Live weather shows a Weather data by Open-Meteo.com badge
- Sample weather shows Sample weather, not real
- Without a Gemini key the tip has a Demo mode badge

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Live weather did not answer | Check your internet. Some college networks block outside services. |
| Demo mode is still showing with a key | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| The key was uploaded to GitHub | Delete that key in Google AI Studio immediately and make a new one. |

## Quick quiz

1. Does Open-Meteo need a key?

   <details><summary>Answer</summary>No, not for small non-commercial projects.</details>

2. What happens when the live weather fails?

   <details><summary>Answer</summary>The app shows sample weather and says so.</details>

3. Who chooses the clothes, our program or the AI?

   <details><summary>Answer</summary>Our program. The AI only writes the tip.</details>

---

Next: [Part 15](../part-15/README.md)
