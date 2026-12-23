# Part 12: Blood need form with a map

**Project:** Blood Donor Finder | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Take the blood group, date and hospital, and choose the hospital's position on a map.

After this part you can:

- Show a free map with Leaflet
- Fill form fields with a map click
- Ask the browser for the current location

## The idea in simple words

Telling an auto driver the address is slow. Pointing at the place on a map is quick and clear.

- **Leaflet:** A free JavaScript library that shows maps in a web page.
- **OpenStreetMap:** A free world map made by volunteers. We must show its name on the map.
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

Open http://127.0.0.1:8000/needs/add/ in your browser.

## Build it yourself, step by step

1. Create the `Need` model and migrate.
2. Set `SECURE_REFERRER_POLICY` so OpenStreetMap accepts our requests.
3. Write `map.js` and `_map.html`.
4. Create `NeedForm` with its checks.
5. Write the need views, URLs and templates.
6. Click the map and see the numbers change.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `donors/admin.py` | changed |
| `donors/forms.py` | changed |
| `donors/migrations/0003_need.py` | new |
| `donors/models.py` | changed |
| `donors/static/donors/map.js` | new |
| `donors/static/donors/style.css` | changed |
| `donors/templates/donors/_map.html` | new |
| `donors/templates/donors/base.html` | changed |
| `donors/templates/donors/need_detail.html` | new |
| `donors/templates/donors/need_form.html` | new |
| `donors/templates/donors/need_list.html` | new |
| `donors/urls.py` | changed |
| `donors/views.py` | changed |

## Code explained

### A click fills the form

`donors/static/donors/map.js`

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

### Prepare the pins in Python

`donors/views.py`

```python
"markers": [
    {"lat": area.lat, "lng": area.lng, "kind": "soft", "label": str(number),
     "title": area.name, "text": area.city}
    for number, area in enumerate(areas, start=1)
],
```

- Each area becomes one dictionary.
- `json_script` sends this list safely to JavaScript.
- We send area centres, never the place of one donor.

### No dates in the past

`donors/forms.py`

```python
def clean_needed_by(self):
    day = self.cleaned_data["needed_by"]
    if day < timezone.localdate():
        raise forms.ValidationError("Please choose today or a later date.")
    return day
```

- `localdate()` is today's date in India.
- The error is shown below the date box.

## Expected output

- A map shows 8 numbered areas
- The same areas are written in a list below the map
- Clicking the map fills latitude and longitude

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

2. Why do we show area centres and not homes?

   <details><summary>Answer</summary>A home position is private. The area is enough to know the distance.</details>

3. Can a page read your location without asking?

   <details><summary>Answer</summary>No. The browser asks you first.</details>

---

Next: [Part 13](../part-13/README.md)
