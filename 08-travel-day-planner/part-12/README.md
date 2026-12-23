# Part 12: Trip form with a map

**Project:** AI Travel Day Planner | **Day 12 of 21** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Take the city, date, time, budget and interests, and let the user choose a start point on a map.

After this part you can:

- Show a free map with Leaflet
- Fill form fields with a map click
- Save a list of interests

## The idea in simple words

Telling a taxi driver your plan is easier when you point at a map. The form collects the facts and the map lets you point.

- **Leaflet:** A free JavaScript library that shows maps in a web page.
- **OpenStreetMap:** A free world map made by volunteers. We must show its name on the map.
- **JSONField:** One column that can keep a Python list, such as the interests.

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

Open http://127.0.0.1:8000/trips/add/ in your browser.

## Build it yourself, step by step

1. Create the `Trip` model and migrate.
2. Set `SECURE_REFERRER_POLICY` so OpenStreetMap accepts our requests.
3. Write `map.js` and `_map.html`.
4. Create `TripForm` with checkboxes for interests.
5. Write the trip views, URLs and templates.
6. Click the map and see the numbers change.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `travel/admin.py` | changed |
| `travel/forms.py` | changed |
| `travel/migrations/0003_trip.py` | new |
| `travel/models.py` | changed |
| `travel/services/__init__.py` | new |
| `travel/services/maps.py` | new |
| `travel/static/travel/map.js` | new |
| `travel/static/travel/style.css` | changed |
| `travel/templates/travel/_map.html` | new |
| `travel/templates/travel/base.html` | changed |
| `travel/templates/travel/trip_detail.html` | new |
| `travel/templates/travel/trip_form.html` | new |
| `travel/urls.py` | changed |
| `travel/views.py` | changed |

## Code explained

### Put pins on the map

`travel/static/travel/map.js`

```text
const points = mapData.markers.map((marker) => {
  const point = [marker.lat, marker.lng];
  const pin = L.marker(point, { icon: makePin(marker), title: marker.title });
  pin.bindPopup(makePopup(marker)).addTo(map);
  return point;
});
```

- Every marker in our JSON becomes one pin.
- The popup uses plain text, so user text is safe.

### A click fills the form

`travel/static/travel/map.js`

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

### No trips in the past

`travel/forms.py`

```python
def clean_date(self):
    date = self.cleaned_data["date"]
    if date < timezone.localdate():
        raise forms.ValidationError("Please choose today or a later date.")
    return date
```

- `localdate()` is today's date in India.
- The error is shown below the date box.

## Expected output

- A map shows 8 numbered places of the city
- The same places are written in a list below the map
- Saving shows the places that match your interests

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The map is grey, with no streets | Check your internet. The list still works without the map. |
| The map is not visible at all | The map box needs a height in CSS. |
| `Access blocked` on map pictures | Set `SECURE_REFERRER_POLICY` as shown in settings. |

## Quick quiz

1. Which library draws the map?

   <details><summary>Answer</summary>Leaflet.</details>

2. Why do we also show the places as a list?

   <details><summary>Answer</summary>It works without the map, and also for people who cannot see the map.</details>

3. Why must the map box have a height?

   <details><summary>Answer</summary>Without a height it is 0 pixels tall and nobody can see it.</details>

---

Next: [Part 13](../part-13/README.md)
