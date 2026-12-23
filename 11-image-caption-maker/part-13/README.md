# Part 13: Main logic: from photo to caption

**Project:** Image Caption and Hashtag Maker | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Read colours, light and shape from the photo and use them to fill caption sentences and hashtags.

After this part you can:

- Find the main colours of a photo
- Measure how bright a photo is
- Fill sentences with values

## The idea in simple words

Remember the fill-in-the-blanks questions in school. We have ready sentences with empty places, and the photo tells us which words to write there.

- **Average light:** 0 is black and 255 is white. The average tells us if the photo is dark, soft or bright.
- **Nearest colour:** Every pixel votes for the closest name in our colour list.
- **Text template:** A sentence with places such as `{title}` that Python fills in.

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

Open http://127.0.0.1:8000/posts/ in your browser.

## Build it yourself, step by step

1. Write `services/photo_facts.py` and test it with `samples/sunset.jpg` in the shell.
2. Write the sentences in `services/caption_maker.py`.
3. Add `make_captions` and `make_hashtags`.
4. Write the `post_suggest` view and URL.
5. Create `suggestion.html`.

## Files in this part

| File | Status |
|---|---|
| `captions/services/caption_maker.py` | new |
| `captions/services/photo_facts.py` | new |
| `captions/static/captions/style.css` | changed |
| `captions/templates/captions/_facts.html` | new |
| `captions/templates/captions/post_detail.html` | changed |
| `captions/templates/captions/suggestion.html` | new |
| `captions/urls.py` | changed |
| `captions/views.py` | changed |

## Code explained

### Pixels vote for a colour

`captions/services/photo_facts.py`

```python
def nearest_colour(pixel):
    return min(COLOURS, key=lambda name: math.dist(COLOURS[name], pixel))


def main_colours(photo):
    """Up to three colour names that cover at least 10% of the photo."""
    data = photo.resize((40, 40)).tobytes()
    votes = Counter(nearest_colour(data[i:i + 3]) for i in range(0, len(data), 3))
    return [name for name, count in votes.most_common(3) if count >= 160]
```

- `math.dist` is the distance between two colours.
- 1,600 pixels vote. A colour needs 160 votes, which is 10%.

### Dark, soft or bright

`captions/services/photo_facts.py`

```python
def light(photo):
    data = photo.convert("L").resize((40, 40)).tobytes()
    average = sum(data) / len(data)  # 0 is black, 255 is white
    if average < 90:
        return "dark"
    return "bright" if average > 165 else "soft"
```

- `convert("L")` makes the photo grey.
- Below 90 is dark and above 165 is bright.

### Hashtags from topic and photo

`captions/services/caption_maker.py`

```python
def make_hashtags(topic, mood, facts):
    tags = topic.hashtags.split()
    tags += [f"#{colour.replace(' ', '')}" for colour in facts["colours"][:2]]
    tags += [f"#{mood}", f"#{facts['light']}light"]
    return list(dict.fromkeys(tags))[:10]
```

- First the tags of the topic, then colour, mood and light.
- `dict.fromkeys` removes repeats and `[:10]` keeps ten at most.

## Expected output

- The beach photo is tall and has blue in its colours
- Three captions fit the chosen mood
- The hashtags include the topic and a colour

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `KeyError: 'title'` | Every name in the sentence needs a value in `values`. |
| The colour names look wrong | Add more colours to `COLOURS` or change their numbers. |
| `405 Method Not Allowed` | The page starts with a POST form, not with a link. |

## Quick quiz

1. What does an average light of 250 mean?

   <details><summary>Answer</summary>The photo is almost white, so it is bright.</details>

2. Does this code know what is in the photo?

   <details><summary>Answer</summary>No. It knows only colours, light and shape. The topic comes from the user.</details>

3. Why do we make the photo small first?

   <details><summary>Answer</summary>Counting 1,600 pixels is much faster than counting millions.</details>

---

Next: [Part 14](../part-14/README.md)
