# Part 18: Build a REST API

**Project:** Weather-Based Outfit Recommender | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

## Goal

Offer the same features as JSON, so a mobile app or another website can use them.

After this part you can:

- Create serializers
- Create API views with viewsets
- Test the API in the browser

## The idea in simple words

A tailor sends only the measurements to the workshop, not a photo of the customer. An API works in the same way. It sends only the useful data, and the other program decides how to show it.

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
2. Create the folder `outfits/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `outfits/api/__init__.py` | new |
| `outfits/api/serializers.py` | new |
| `outfits/api/urls.py` | new |
| `outfits/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Object to JSON

`outfits/api/serializers.py`

```python
class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClothingItem
        fields = ["id", "name", "kind", "colour", "warmth", "rain_safe", "occasions"]
```

- `fields` decides what is visible in the API.
- The owner is not shown.

### Read, create, delete

`outfits/api/views.py`

```python
class PlanViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return self.request.user.plans.all()

    def perform_create(self, serializer):
        serializer.instance = make_plan(self.request.user, **serializer.validated_data)
```

- Only the user's own plans are returned.
- Creating a plan uses the same service as the website.

### Automatic URLs

`outfits/api/urls.py`

```python
router = DefaultRouter()
router.register("items", views.ItemViewSet, basename="api-item")
router.register("cities", views.CityViewSet, basename="api-city")
router.register("plans", views.PlanViewSet, basename="api-plan")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/items/` returns clothes as JSON
- Sending city and occasion to `/api/plans/` creates a plan
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk` for the city | Send the number of a city from `/api/cities/`. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why reuse make_plan in the API?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
