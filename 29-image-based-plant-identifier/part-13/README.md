# Part 13: Main logic: points for each plant

**Project:** Image-Based Plant Identifier | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Compare the answers and the photo colour with every plant and show the three closest ones.

After this part you can:

- Read a leaf colour with Pillow
- Give points for equal facts
- Show an honest confidence

## The idea in simple words

It is like the game Guess Who. Each answer removes some faces. We do not remove plants, we give points, so one wrong answer does not spoil the game.

- **Score:** The sum of points for all facts that are the same. The maximum is 100.
- **Weight:** Important facts give more points. Shape gives 40, colour only 10.
- **Confidence:** How clear the winner is. It is good only when the second plant is far behind.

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

1. Write `read_colour` in `services/leaf_colour.py`.
2. Write `compare`, `find_matches` and `get_confidence` in `services/identify.py`.
3. Write the `leaf_identify` view and URL.
4. Create `result.html`.
5. Test with the sample photos and correct answers.

## Files in this part

| File | Status |
|---|---|
| `plantid/services/identify.py` | new |
| `plantid/services/leaf_colour.py` | new |
| `plantid/static/plantid/style.css` | changed |
| `plantid/templates/plantid/leaf_detail.html` | changed |
| `plantid/templates/plantid/result.html` | new |
| `plantid/urls.py` | changed |
| `plantid/views.py` | changed |

## Code explained

### Points for one plant

`plantid/services/identify.py`

```python
same = [key for key in POINTS if answers[key] and answers[key] == getattr(plant, key)]
return {
    "plant": plant,
    "score": sum(POINTS[key] for key in same),
    "reasons": ", ".join(NAMES[key] for key in same),
}
```

- `getattr(plant, key)` reads the field with that name.
- A Not sure answer is empty, so it gives no points.

### The three closest plants

`plantid/services/identify.py`

```python
def find_matches(answers, plants):
    """The three closest plants, best first."""
    results = [compare(plant, answers) for plant in plants]
    results.sort(key=lambda result: result["score"], reverse=True)
    return [result for result in results[:3] if result["score"] > 0]
```

- Every plant gets a result.
- We sort by points and keep three.

### How sure are we?

`plantid/services/identify.py`

```python
best = matches[0]["score"] if matches else 0
second = matches[1]["score"] if len(matches) > 1 else 0
if best >= 80 and best - second >= 20:
    return "good"
return "fair" if best >= 60 else "low"
```

- Two plants with 90 and 100 points are both possible, so the answer is only fair.
- Good needs a distance of 20 points.

## Expected output

- `hibiscus_leaf.jpg` with oval, small teeth, 6 to 15 cm and no smell gives Hibiscus with 100 points
- The second plant has only 70 points, so confidence is good
- With only Not sure answers the confidence is low

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `KeyError: 'leaf_colour'` | The answers dictionary needs all five keys. |
| The wrong plant wins | Check the leaf facts in the plant list and your own answers. |
| `405 Method Not Allowed` | The search starts with a POST form, not with a link. |

## Quick quiz

1. Why does shape give more points than colour?

   <details><summary>Answer</summary>The shape stays the same, but light changes the colour in a photo.</details>

2. What happens with a Not sure answer?

   <details><summary>Answer</summary>It gives no points to any plant.</details>

3. Can a plant with 100 points be wrong?

   <details><summary>Answer</summary>Yes. A plant that is not in our list can have the same leaf facts.</details>

---

Next: [Part 14](../part-14/README.md)
