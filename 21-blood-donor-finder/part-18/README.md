# Part 18: Build a REST API

**Project:** Blood Donor Finder | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `donors/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `donors/api/__init__.py` | new |
| `donors/api/serializers.py` | new |
| `donors/api/urls.py` | new |
| `donors/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Object to JSON, without secrets

`donors/api/serializers.py`

```python
class DonorSerializer(serializers.ModelSerializer):
    """No full name and no phone number here."""
    area = serializers.StringRelatedField()

    class Meta:
        model = Donor
        fields = ["id", "short_name", "blood_group", "area"]
```

- `fields` decides what is visible in the API.
- The full name and the phone are not in the list.

### An extra address

`donors/api/views.py`

```python
@action(detail=True)
def matches(self, request, pk=None):
    """GET /api/needs/1/matches/"""
    return Response([
        {"donor": DonorSerializer(match["donor"]).data, "km": match["km"]}
        for match in matches_for(self.get_object())
    ])
```

- `@action` adds `/api/needs/1/matches/`.
- It uses the same `matches_for` as the web page.

### Automatic URLs

`donors/api/urls.py`

```python
router = DefaultRouter()
router.register("areas", views.AreaViewSet, basename="api-areas")
router.register("donors", views.DonorViewSet, basename="api-donors")
router.register("needs", views.NeedViewSet, basename="api-needs")
router.register("requests", views.ContactRequestViewSet, basename="api-requests")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/donors/` returns donors as JSON, without phone numbers
- `/api/needs/1/matches/` returns matching donors with distance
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

3. Why do we write the fields one by one?

   <details><summary>Answer</summary>So a private field is never shown by mistake.</details>

---

Next: [Part 19](../part-19/README.md)
