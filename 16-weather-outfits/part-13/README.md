# Part 13: Main logic: build and score outfits

**Project:** Weather-Based Outfit Recommender | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Try every combination of clothes, give each outfit a score and show the best three.

After this part you can:

- Combine lists with product()
- Score warmth, rain, occasion and colour
- Show different and clear results

## The idea in simple words

Your mother looks at the sky, then at the cupboard. This shirt, those trousers, no jacket, take the umbrella. She tries outfits in her head and says the best one. Our program does the same.

- **Combination:** 7 tops and 5 bottoms make 35 pairs. `product()` lists all of them.
- **Weight:** Warmth 40 points, rain 25, occasion 25 and colour 10.
- **Condition:** Rain points count only when the chance of rain is 50% or more.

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

1. Write the four score parts in `services/stylist.py`.
2. Add `make_outfits` and `choose_different`.
3. Create `OutfitForm` from `WeatherForm`.
4. Write the `wear` view and URL.
5. Create `wear.html` and `_result.html`.
6. Test: Mumbai and Office, then Shimla and College.

## Files in this part

| File | Status |
|---|---|
| `outfits/forms.py` | changed |
| `outfits/services/stylist.py` | new |
| `outfits/templates/outfits/_result.html` | new |
| `outfits/templates/outfits/base.html` | changed |
| `outfits/templates/outfits/home.html` | changed |
| `outfits/templates/outfits/wear.html` | new |
| `outfits/urls.py` | changed |
| `outfits/views.py` | changed |

## Code explained

### Warm, but not too warm

`outfits/services/stylist.py`

```python
def warmth_part(clothes, feels):
    # Shoes do not change much, so we do not count them.
    total = sum(item.warmth for item in clothes if item.kind != "shoes")
    gap = total - needed_warmth(feels)
    points = max(0, WARMTH_POINTS - 8 * abs(gap))
    if abs(gap) <= 1:
        return points, f"Right warmth for {feels} degrees"
    return points, f"A little too {'warm' if gap > 0 else 'light'} for {feels} degrees"
```

- We add the warmth of the clothes and compare it with the needed number.
- Each step too much or too little costs 8 points.

### Add the parts

`outfits/services/stylist.py`

```python
def score_outfit(clothes, umbrella, weather, occasion):
    parts = [warmth_part(clothes, weather["feels"]), occasion_part(clothes, occasion),
             colour_part(clothes)]
    possible = WARMTH_POINTS + OCCASION_POINTS + COLOUR_POINTS
    if weather["rain"] >= 50:  # rain counts only when it is likely
        parts.insert(1, rain_part(clothes, umbrella))
        possible += RAIN_POINTS
    score = round(100 * sum(points for points, _ in parts) / possible)
    return score, [reason for _, reason in parts]
```

- Every part gives points and one reason.
- On a dry day the rain part is left out.

### Try the outfits

`outfits/services/stylist.py`

```python
for body, outer, shoes in product(bodies, outers, groups.get("shoes", [])):
    clothes = [*body, *([outer] if outer else []), shoes]
    score, reasons = score_outfit(clothes, umbrella, weather, occasion)
    results.append((score, clothes, reasons))
```

- `None` means no jacket.
- `*body` puts the top and bottom, or the one-piece, in the list.

## Expected output

- Mumbai and Office gives rain boots and an umbrella
- Shimla gives warm layers
- Every outfit shows its score and reasons

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The page is very slow | Too many combinations. Keep at most 12 items of each type. |
| All three outfits look the same | Use each top only once. See `choose_different`. |
| `product` gives an empty list | One list is empty, for example no shoes. Show a friendly message. |

## Quick quiz

1. How many pairs do 7 tops and 5 bottoms make?

   <details><summary>Answer</summary>35, because 7 x 5 = 35.</details>

2. Why is None in the list of jackets?

   <details><summary>Answer</summary>So the program also tries outfits without a jacket.</details>

3. When do rain points count?

   <details><summary>Answer</summary>When the chance of rain is 50% or more.</details>

---

Next: [Part 14](../part-14/README.md)
