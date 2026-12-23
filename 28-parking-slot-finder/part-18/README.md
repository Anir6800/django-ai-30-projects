# Part 18: Build a REST API

**Project:** Smart Parking Slot Finder | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `parking/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `parking/api/__init__.py` | new |
| `parking/api/serializers.py` | new |
| `parking/api/urls.py` | new |
| `parking/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Check the time

`parking/api/serializers.py`

```python
def validate_start(self, start):
    if start.minute or start.second or start.microsecond:
        raise serializers.ValidationError("Use a full hour, for example 14:00.")
    if not this_hour() <= start <= this_hour() + timedelta(days=30):
        raise serializers.ValidationError("Choose a time in the next 30 days.")
    return start
```

- Our slots start at full hours only.
- `ValidationError` becomes a `400` answer with a clear text.

### Free slots in the API

`parking/api/views.py`

```python
@action(detail=False)
def free(self, request):
    """GET /api/areas/free/?lat=23&lng=72.5&vehicle=car&start=2030-01-31T10:00&hours=2"""
    search = FreeSerializer(data=request.query_params)
    search.is_valid(raise_exception=True)
    return Response([
        {"area": AreaSerializer(result["area"]).data,
         "km": result["km"], "free": result["free"]}
        for result in find_areas(**search.validated_data)
    ])
```

- The values in the address are checked first.
- It uses the same `find_areas` as the web page.

### Book with the API

`parking/api/views.py`

```python
def create(self, request):
    new = NewBookingSerializer(data=request.data)
    new.is_valid(raise_exception=True)
    booking = book(request.user, **new.validated_data)
    if booking is None:
        return Response({"detail": "No slot is free."}, status=status.HTTP_409_CONFLICT)
    return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)
```

- It uses the same safe `book` function.
- `409 Conflict` means: somebody else has the slot.

## Expected output

- `/api/areas/` returns parking areas as JSON
- `/api/bookings/` returns only your own bookings
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `400` with `Use a full hour` | Send a start time such as `T14:00`, not `T14:20`. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why reuse book in the API?

   <details><summary>Answer</summary>The overlap rule stays in one place, so it cannot be forgotten.</details>

---

Next: [Part 19](../part-19/README.md)
