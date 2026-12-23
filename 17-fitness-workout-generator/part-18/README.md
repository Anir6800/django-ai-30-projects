# Part 18: Build a REST API

**Project:** AI Fitness Workout Generator | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `fitness/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `fitness/api/__init__.py` | new |
| `fitness/api/serializers.py` | new |
| `fitness/api/urls.py` | new |
| `fitness/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### From plan to JSON

`fitness/api/serializers.py`

```python
class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id", "start", "goal", "week", "tips", "source"]
        read_only_fields = fields
```

- `week` is already a list, so it becomes JSON directly.
- `read_only_fields` stops changes from outside.

### Read more, change less

`fitness/api/views.py`

```python
def get_queryset(self):
    """Read the samples and your own exercises. Change only your own."""
    if self.request.method in SAFE_METHODS:
        return Exercise.objects.visible_to(self.request.user)
    return Exercise.objects.filter(owner=self.request.user)
```

- GET shows the samples and your own exercises.
- Edit and delete find only your own.

### Build a week with POST

`fitness/api/views.py`

```python
def create(self, request):
    """POST without data builds and saves a new week from your profile."""
    if not Profile.objects.filter(user=request.user).exists():
        raise ValidationError("Fill in your profile on the website first.")
    return Response(PlanSerializer(save_plan(request.user)).data, status=201)
```

- The same `save_plan` function as on the website.
- Without a profile the answer is a clear error.

## Expected output

- `/api/exercises/` returns exercises as JSON
- `/api/plans/` returns only your own plans
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `400 Bad Request` when building a week | Fill in your profile first. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why use the same service function in the page and the API?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
