# Part 18: Build a REST API

**Project:** Local Service Finder | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `services_app/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `requirements.txt` | changed |
| `services_app/api/__init__.py` | new |
| `services_app/api/serializers.py` | new |
| `services_app/api/urls.py` | new |
| `services_app/api/views.py` | new |

## Code explained

### Object to JSON

`services_app/api/serializers.py`

```python
class ProviderSerializer(serializers.ModelSerializer):
    """The phone number is private, so it is not here."""
    area = serializers.StringRelatedField()
    average_stars = serializers.ReadOnlyField()

    class Meta:
        model = Provider
        fields = ["id", "name", "category", "area", "rate", "experience", "about",
                  "average_stars"]
```

- `fields` decides what is visible in the API.
- The phone number is not in the list.

### Nearby search in the API

`services_app/api/views.py`

```python
@action(detail=False)
def nearby(self, request):
    """GET /api/providers/nearby/?lat=23.03&lng=72.56"""
    search = NearbySerializer(data=request.query_params)
    search.is_valid(raise_exception=True)
    return Response([
        {"provider": ProviderSerializer(result["provider"]).data,
         "km": result["km"], "score": result["score"]}
        for result in find_nearby(**search.validated_data)
    ])
```

- The numbers in the address are checked first.
- It uses the same `find_nearby` as the web page.

### Automatic URLs

`services_app/api/urls.py`

```python
router = DefaultRouter()
router.register("providers", views.ProviderViewSet, basename="api-providers")
router.register("bookings", views.BookingViewSet, basename="api-bookings")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/providers/` returns providers as JSON, without phone numbers
- `/api/providers/nearby/?lat=23.03&lng=72.56` returns distance and score
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| Private fields are visible in the JSON | Never use `fields = "__all__"` for personal data. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why reuse find_nearby in the API?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
