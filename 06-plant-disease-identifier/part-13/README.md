# Part 13: Main logic: read the leaf colours

**Project:** Plant Disease Identifier | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Measure how green, yellow, brown and white the leaf is, and list diseases with the same sign.

After this part you can:

- Read the pixels of a photo
- Change colours into names
- Show an honest confidence

## The idea in simple words

A farmer first looks at the leaf from far away: is it green, yellow, brown or powdery? Our app does the same first look. It does not replace the expert who studies the plant.

- **Pixel:** One tiny dot of a photo. We use a small copy with 10,000 dots.
- **HSV:** Three numbers for a colour: which colour, how strong and how light.
- **Confidence:** How sure the app is. Ours says only low or medium, never high.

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

Open http://127.0.0.1:8000/leaves/ in your browser.

## Build it yourself, step by step

1. Write `pixel_colour` in `services/leaf_colours.py`.
2. Count the colours in `colour_shares`.
3. Choose the sign in `check_leaf`.
4. Write the `leaf_check` view and URL.
5. Create `_result.html`, `_diseases.html` and `result.html`.
6. Test with all four sample photos.

## Files in this part

| File | Status |
|---|---|
| `plantcare/services/leaf_colours.py` | new |
| `plantcare/static/plantcare/style.css` | changed |
| `plantcare/templates/plantcare/_diseases.html` | new |
| `plantcare/templates/plantcare/_result.html` | new |
| `plantcare/templates/plantcare/leaf_detail.html` | changed |
| `plantcare/templates/plantcare/result.html` | new |
| `plantcare/urls.py` | changed |
| `plantcare/views.py` | changed |

## Code explained

### Give each pixel a name

`plantcare/services/leaf_colours.py`

```python
def pixel_colour(hue, strength, light):
    """Names one pixel. Pillow gives all three numbers from 0 to 255."""
    if strength < 45:
        return "white" if light > 175 else "other"  # grey, black or shadow
    if hue < 27 or hue > 240:
        return "brown" if light < 190 else "other"
    if hue < 45:
        return "yellow" if light > 110 else "brown"
    return "green" if hue < 125 else "other"
```

- Weak colours are white, grey or black.
- `hue` is the kind of colour: small is red or brown, then yellow, then green.
- Dark yellow counts as brown.

### Count the colours

`plantcare/services/leaf_colours.py`

```python
data = middle.resize((100, 100)).convert("HSV").tobytes()
counts = {"green": 0, "yellow": 0, "brown": 0, "white": 0, "other": 0}
for i in range(0, len(data), 3):
    counts[pixel_colour(*data[i:i + 3])] += 1
total = 10_000 - counts.pop("other")
if total < 4_000 or counts["white"] > 0.9 * total:
```

- We make the middle of the photo small, so counting is fast.
- Every 3 numbers are one pixel.

### Choose the strongest sign

`plantcare/services/leaf_colours.py`

```python
strength = {sign: shares[sign] / limit for sign, limit in LIMITS.items()}
sign = max(strength, key=strength.get)
if strength[sign] < 1:
    return {"sign": "none", "confidence": "low", "shares": shares}
# We never say "high", because many problems can have the same colour.
confidence = "medium" if strength[sign] >= 2 else "low"
return {"sign": sign, "confidence": confidence, "shares": shares}
```

- 8% brown, 20% yellow or 12% white is the limit.
- Below every limit, the answer is no clear sign.
- Double the limit gives medium confidence.

## Expected output

- `brown_spots_leaf.jpg` with crop Tomato shows Brown areas found
- Early blight is listed as possible, not certain
- `healthy_leaf.jpg` shows No clear colour sign found

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The background is counted too | Use only the middle of the photo and let the leaf fill it. |
| Every leaf looks yellow | The light may be yellow. Take the photo in daylight. |
| `405 Method Not Allowed` | The check starts with a POST form, not with a link. |

## Quick quiz

1. Why do we use only the middle of the photo?

   <details><summary>Answer</summary>The edges often show the background and not the leaf.</details>

2. Why does the app never say high confidence?

   <details><summary>Answer</summary>Many problems have the same colour, so colour alone cannot be sure.</details>

3. What can a yellow leaf mean apart from disease?

   <details><summary>Answer</summary>Too much or too little water, or missing nutrients.</details>

---

Next: [Part 14](../part-14/README.md)
