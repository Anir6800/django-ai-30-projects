# Part 18: Build a REST API

**Project:** Smart Lost-and-Found Matcher | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

## Goal

Offer the same features as JSON, so a mobile app or another website can use them.

After this part you can:

- Create serializers
- Create API views with viewsets
- Test the API in the browser

## The idea in simple words

A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.

- **REST API:** Web addresses that send and receive data as JSON, not HTML.
- **Serializer:** Changes a Python object into JSON and checks incoming data.
- **ViewSet:** One class that gives list, detail, create and delete.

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

Open http://127.0.0.1:8000/api/ (login first) in your browser.

## Build it yourself, step by step

1. Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.
2. Create the folder `lostfound/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `lostfound/api/__init__.py` | new |
| `lostfound/api/serializers.py` | new |
| `lostfound/api/urls.py` | new |
| `lostfound/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Object to JSON

`lostfound/api/serializers.py`

```python
class ItemSerializer(serializers.ModelSerializer):
    # "contact" is private, so it is not in this list.
    class Meta:
        model = Item
        fields = ["id", "kind", "title", "category", "colour",
                  "place", "date", "description"]
```

- `fields` decides what is visible in the API.
- The contact is private, so it is not in the list.

### An extra address for matches

`lostfound/api/views.py`

```python
@action(detail=True)
def matches(self, request, pk=None):
    """/api/items/5/matches/ works only for your own items."""
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    found = find_matches(item, self.get_queryset().exclude(owner=request.user))[:5]
    return Response([
        {**match, "item": self.get_serializer(match["item"]).data} for match in found
    ])
```

- `@action` adds `/api/items/5/matches/`.
- It uses the same `find_matches` as the web page.
- The search includes the owner, so other users get a 404.

### Automatic URLs

`lostfound/api/urls.py`

```python
router = DefaultRouter()
router.register("places", views.PlaceViewSet)
router.register("items", views.ItemViewSet)
router.register("claims", views.ClaimViewSet, basename="api-claim")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/items/` returns items as JSON, without any contact
- `/api/items/5/matches/` returns the matches of your own item number 5
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk - object does not exist` | The number is wrong, or that row belongs to another user. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why does the API use the same service functions as the pages?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
