# Part 18: Build a REST API

**Project:** AI Language Pronunciation Assistant | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

## Goal

Offer the same features as JSON, so a mobile app or another website can use them.

After this part you can:

- Create serializers
- Create API views
- Test the API in the browser

## The idea in simple words

A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.

- **REST API:** Web addresses that send and receive data as JSON, not HTML.
- **Serializer:** Changes a Python object into JSON and checks incoming data.
- **ViewSet:** One class that gives several actions, such as list and detail.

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
2. Create the folder `speaking/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `requirements.txt` | changed |
| `speaking/api/__init__.py` | new |
| `speaking/api/serializers.py` | new |
| `speaking/api/urls.py` | new |
| `speaking/api/views.py` | new |

## Code explained

### Object to JSON

`speaking/api/serializers.py`

```python
class PhraseSerializer(serializers.ModelSerializer):
    language = serializers.CharField(source="language.name")

    class Meta:
        model = Phrase
        fields = ["id", "language", "level", "text", "meaning"]
```

- `fields` decides what is visible in the API.
- `source` shows the language's name, not its number.

### List, open, create, delete

`speaking/api/views.py`

```python
class AttemptViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = AttemptSerializer

    def get_queryset(self):
        return self.request.user.attempts.all()

    def perform_create(self, serializer):
        serializer.instance = save_attempt(self.request.user, **serializer.validated_data)
```

- Only the user's own attempts are returned.
- It uses the same `save_attempt` as the web page.

### Automatic URLs

`speaking/api/urls.py`

```python
router = DefaultRouter()
router.register("phrases", views.PhraseViewSet, basename="api-phrase")
router.register("attempts", views.AttemptViewSet, basename="api-attempt")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/phrases/` returns phrases as JSON
- Sending a phrase number and a text to `/api/attempts/` saves an attempt
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk - object does not exist` | Use a phrase number from `/api/phrases/`. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why does the API use the same service functions as the pages?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
