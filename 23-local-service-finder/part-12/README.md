# Part 12: Near me: search on a map

**Project:** Local Service Finder | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let users choose their place on a map and see providers sorted by distance.

After this part you can:

- Show a free map with Leaflet
- Calculate distance with the haversine formula
- Build a search form that uses GET

## The idea in simple words

When you ask a friend for a good electrician, the friend first asks where you live. The map asks the same question.

- **Leaflet:** A free JavaScript library that shows maps in a web page.
- **Haversine:** A formula for the distance between two points on a round Earth.
- **Geolocation:** The browser can tell the page where you are, but only if you allow it.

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

Open http://127.0.0.1:8000/nearby/ in your browser.

## Build it yourself, step by step

1. Set `SECURE_REFERRER_POLICY` so OpenStreetMap accepts our requests.
2. Write `map.js` and `_map.html`.
3. Write `services/distance.py` and `services/nearby.py`.
4. Create `NearbyForm`, the `nearby` view and its URL.
5. Create `nearby.html` with the form, the map and the list.
6. Click the map and search again.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `services_app/forms.py` | changed |
| `services_app/services/__init__.py` | new |
| `services_app/services/distance.py` | new |
| `services_app/services/nearby.py` | new |
| `services_app/static/services_app/map.js` | new |
| `services_app/static/services_app/style.css` | changed |
| `services_app/templates/services_app/_map.html` | new |
| `services_app/templates/services_app/base.html` | changed |
| `services_app/templates/services_app/home.html` | changed |
| `services_app/templates/services_app/nearby.html` | new |
| `services_app/urls.py` | changed |
| `services_app/views.py` | changed |

## Code explained

### Distance in km

`services_app/services/distance.py`

```python
def distance_km(lat1, lng1, lat2, lng2):
    """The haversine formula: straight-line distance on a round Earth."""
    lat1, lng1, lat2, lng2 = map(radians, (lat1, lng1, lat2, lng2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))
```

- This is a straight line, not a road.
- The real road is usually longer.

### Keep only near providers

`services_app/services/nearby.py`

```python
def find_nearby(lat, lng, max_km, category=""):
    providers = Provider.objects.select_related("area", "owner")
    if category:
        providers = providers.filter(category=category)
    results = []
    for provider in providers:
        km = distance_km(lat, lng, provider.area.lat, provider.area.lng)
        if km <= max_km:
            results.append({"provider": provider, "km": round(km, 1)})
    return sorted(results, key=lambda result: result["km"])
```

- We measure to the centre of the provider's area.
- The list is sorted, so the nearest comes first.

### A click fills the form

`services_app/static/services_app/map.js`

```text
function choose(lat, lng) {
  latBox.value = lat.toFixed(4);
  lngBox.value = lng.toFixed(4);
  if (pin) pin.remove();
  pin = L.marker([lat, lng], { icon: makePin({ kind: "me", label: "You" }) }).addTo(map);
}
```

- `toFixed(4)` keeps four decimal places.
- The old pin is removed before a new one is added.

## Expected output

- The map shows how many providers work in each area
- The same providers are in a list below, nearest first
- Clicking the map changes latitude and longitude

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The map is grey, with no streets | Check your internet. The list and the form still work. |
| The map is not visible at all | The map box needs a height in CSS. |
| `Use my location` does nothing | Browsers allow it only on `127.0.0.1`, `localhost` or HTTPS sites. |

## Quick quiz

1. Which library draws the map?

   <details><summary>Answer</summary>Leaflet.</details>

2. Why does this form use GET?

   <details><summary>Answer</summary>It only reads data, and the search link can be shared.</details>

3. Why do we use area centres?

   <details><summary>Answer</summary>A provider's home position is private.</details>

---

Next: [Part 13](../part-13/README.md)
