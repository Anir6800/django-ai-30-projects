# Part 13: Main logic: fair price and compare

**Project:** Second-Hand Product Marketplace | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Find a fair price from similar items and compare up to three products side by side.

After this part you can:

- Calculate a weighted average
- Explain a result to the user
- Keep a small list in the session

## The idea in simple words

Before you sell your bicycle, you ask what others paid. You trust a friend with a similar bicycle more than one with a very old bicycle. Our weights do the same.

- **Share:** The price now divided by the price when new. 6,000 of 12,000 is a share of 50%.
- **Weighted average:** An average where similar items count more than others.
- **Session:** A small store for one visitor. It works even without login.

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

Open http://127.0.0.1:8000/products/ in your browser.

## Build it yourself, step by step

1. Write `services/fair_price.py`.
2. Add the `similar` method to `Product`.
3. Show the range and the verdict on the detail page.
4. Write the `compare_change` and `compare` views.
5. Create `compare.html` and `_verdict.html`.
6. Add Compare to the menu.

## Files in this part

| File | Status |
|---|---|
| `market/models.py` | changed |
| `market/services/fair_price.py` | new |
| `market/static/market/style.css` | changed |
| `market/templates/market/_verdict.html` | new |
| `market/templates/market/base.html` | changed |
| `market/templates/market/compare.html` | new |
| `market/templates/market/product_detail.html` | changed |
| `market/urls.py` | changed |
| `market/views.py` | changed |

## Code explained

### Who counts more?

`market/services/fair_price.py`

```python
def weight(product, other):
    """Items that are more similar count more: from 1 to 4."""
    points = 1
    if other.condition == product.condition:
        points += 2
    if abs(other.age_years - product.age_years) <= 1:
        points += 1
    return points
```

- Every item of the category counts at least 1.
- The same condition adds 2 and a similar age adds 1.

### From share to price

`market/services/fair_price.py`

```python
total = weights = 0
for other in others:
    points = weight(product, other)
    total += points * other.price / other.original_price
    weights += points
share = total / weights
middle = share * product.original_price
low, high = round_to_ten(middle * 0.9), round_to_ten(middle * 1.1)
```

- We add share times weight and divide by all weights.
- Then we use the new price of our own product.
- The fair range is 10% below and above the middle.

### At most three products

`market/views.py`

```python
if product.pk in chosen:
    chosen.remove(product.pk)
elif len(chosen) < 3:
    chosen.append(product.pk)
else:
    messages.error(request, "You can compare 3 products. Remove one first.")
request.session["compare"] = chosen
```

- A second click removes the product again.
- Save the list back to the session, or Django does not notice the change.

## Expected output

- `Gear bicycle, 26 inch` shows a fair price range and the badge Fair price
- The compare page shows up to three products in columns
- A fourth product gives a friendly message

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `ZeroDivisionError` | The price when new must be at least 1. Keep the validator in the model. |
| The compare list does not change | Write the list back: `request.session["compare"] = chosen`. |
| The product compares with itself | Use `.exclude(pk=self.pk)`. |

## Quick quiz

1. Why do we use the share and not only the price?

   <details><summary>Answer</summary>A costly phone and a cheap phone lose value in a similar way, but their prices are far apart.</details>

2. Why do we need at least three items?

   <details><summary>Answer</summary>One or two prices can be very unusual.</details>

3. Where is the compare list saved?

   <details><summary>Answer</summary>In the session of the visitor.</details>

---

Next: [Part 14](../part-14/README.md)
