# Part 18: Build a REST API

**Project:** AI Travel Day Planner | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `travel/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `requirements.txt` | changed |
| `travel/api/__init__.py` | new |
| `travel/api/serializers.py` | new |
| `travel/api/urls.py` | new |
| `travel/api/views.py` | new |

## Code explained

### Object to JSON

`travel/api/serializers.py`

```python
class PlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ["id", "name", "city", "interest", "lat", "lng", "ticket",
                  "visit_minutes", "opens", "closes", "about"]
```

- `fields` decides what is visible in the API.
- The owner is not shown.

### List, open, create, delete

`travel/api/views.py`

```python
class PlanViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return Plan.objects.filter(trip__owner=self.request.user)

    def perform_create(self, serializer):
        serializer.instance = save_plan(serializer.validated_data["trip"])
```

- Only the user's own plans are returned.
- It uses the same `save_plan` as the web page.

### Automatic URLs

`travel/api/urls.py`

```python
router = DefaultRouter()
router.register("places", views.PlaceViewSet, basename="api-places")
router.register("trips", views.TripViewSet, basename="api-trips")
router.register("plans", views.PlanViewSet, basename="api-plans")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/places/` returns places as JSON
- Sending a trip number to `/api/plans/` creates a plan
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Object of type set is not JSON serializable` | Change the set of interests to a list before saving. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why reuse save_plan in the API?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
