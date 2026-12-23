# Part 12: Cities and sample weather

**Project:** Weather-Based Outfit Recommender | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let the user choose a city, show sample weather for it and explain the numbers in simple words.

After this part you can:

- Store cities with latitude and longitude
- Build a form that reads its choices from the database
- Turn numbers into helpful advice

## The idea in simple words

A flight simulator lets a pilot practise without a real storm. Our sample weather does the same: we can test snow in Shimla and rain in Mumbai on the same day.

- **Latitude and longitude:** Two numbers that give the exact place of a city on the map.
- **ModelChoiceField:** A dropdown that is filled from a database table.
- **Sample data:** Invented values for learning. The page must say that they are not real.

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

Open http://127.0.0.1:8000/weather/ in your browser.

## Build it yourself, step by step

1. Create the `City` model and migrate.
2. Add eight cities to `seed_demo.py` and run it again.
3. Write `services/weather.py`.
4. Create `WeatherForm` and the `weather` view.
5. Create `weather.html` and `_weather.html`.
6. Add Weather to the menu.

## Files in this part

| File | Status |
|---|---|
| `outfits/admin.py` | changed |
| `outfits/forms.py` | changed |
| `outfits/management/commands/seed_demo.py` | changed |
| `outfits/migrations/0003_city.py` | new |
| `outfits/models.py` | changed |
| `outfits/services/__init__.py` | new |
| `outfits/services/weather.py` | new |
| `outfits/templates/outfits/_weather.html` | new |
| `outfits/templates/outfits/base.html` | changed |
| `outfits/templates/outfits/weather.html` | new |
| `outfits/urls.py` | changed |
| `outfits/views.py` | changed |

## Code explained

### One shape for the weather

`outfits/services/weather.py`

```python
def sample_weather(city):
    return {
        "city": city.name, "temperature": city.sample_temperature,
        "feels": city.sample_temperature, "rain": city.sample_rain, "source": "sample",
    }
```

- Every weather source must return the same five names.
- `source` tells the page where the numbers come from.

### Choices from the database

`outfits/forms.py`

```python
class WeatherForm(BootstrapMixin, forms.Form):
    city = forms.ModelChoiceField(City.objects.all(), empty_label="Choose a city")
```

- A new city in the admin appears in the form.
- An unknown city is refused.

### A form that uses GET

`outfits/views.py`

```python
def weather(request):
    form = WeatherForm(request.GET or None)
    context = {"form": form}
    if form.is_valid():
        now = sample_weather(form.cleaned_data["city"])
        context.update(weather=now, advice=describe(now))
    return render(request, "outfits/weather.html", context)
```

- We only read data, so GET is right.
- The address `/weather/?city=1` can be shared.

## Expected output

- The dropdown shows eight cities
- Mumbai shows 27 degrees, 80% rain and an umbrella advice
- A badge says Sample weather, not real

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The dropdown is empty | Run `python manage.py seed_demo` again. |
| `UNIQUE constraint failed: outfits_city.name` | Use `get_or_create`, not `create`, in the seed command. |
| The form shows errors before you choose | Use `request.GET or None`, so an empty address is not checked. |

## Quick quiz

1. Why does the weather form use GET?

   <details><summary>Answer</summary>It only reads data and the link can be shared.</details>

2. What do latitude and longitude tell us?

   <details><summary>Answer</summary>The exact place of the city.</details>

3. Why do we write Sample weather on the page?

   <details><summary>Answer</summary>So nobody believes that the numbers are real.</details>

---

Next: [Part 13](../part-13/README.md)
