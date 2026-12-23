# Part 18: Build a REST API

**Project:** AI News Summary and Bias Detector | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `news/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `news/api/__init__.py` | new |
| `news/api/serializers.py` | new |
| `news/api/urls.py` | new |
| `news/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Object to JSON

`news/api/serializers.py`

```python
class ReportSerializer(serializers.ModelSerializer):
    use_ai = serializers.BooleanField(write_only=True, default=False)
    signs = serializers.ReadOnlyField(source="rows")
    note = serializers.ReadOnlyField(default="This shows language signs, not truth.")
```

- `signs` gives each word with its reason.
- `note` sends our warning to other apps too.

### List, open, create, delete

`news/api/views.py`

```python
class ReportViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                    viewsets.ReadOnlyModelViewSet):
    serializer_class = ReportSerializer

    def get_queryset(self):
        return self.request.user.reports.all()

    def perform_create(self, serializer):
        data = serializer.validated_data
        serializer.instance = create_report(self.request.user, **data)
```

- Only the user's own reports are returned.
- It uses the same `create_report` as the web page.

### Automatic URLs

`news/api/urls.py`

```python
router = DefaultRouter()
router.register("articles", views.ArticleViewSet, basename="api-article")
router.register("reports", views.ReportViewSet, basename="api-report")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/articles/` returns articles as JSON
- Sending an article number to `/api/reports/` makes a report
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk - object does not exist` | Use an article number from `/api/articles/`. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why does the API use the same service functions as the pages?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
