# Part 18: Build a REST API

**Project:** AI Resume Skill-Gap Analyzer | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `analyzer/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `analyzer/api/__init__.py` | new |
| `analyzer/api/serializers.py` | new |
| `analyzer/api/urls.py` | new |
| `analyzer/api/views.py` | new |
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `requirements.txt` | changed |

## Code explained

### Object to JSON

`analyzer/api/serializers.py`

```python
class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = ["id", "title", "company", "description", "created_at"]
```

- `fields` decides what is visible in the API.
- The owner is not shown.

### List, open, create, delete

`analyzer/api/views.py`

```python
class AnalysisViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                      viewsets.ReadOnlyModelViewSet):
    serializer_class = AnalysisSerializer

    def get_queryset(self):
        return self.request.user.analyses.all()

    def perform_create(self, serializer):
        serializer.instance = run_analysis(self.request.user, **serializer.validated_data)
```

- Only the user's own results are returned.
- It uses the same `run_analysis` as the web page.

### Automatic URLs

`analyzer/api/urls.py`

```python
router = DefaultRouter()
router.register("skills", views.SkillViewSet)
router.register("jobs", views.JobViewSet, basename="api-job")
router.register("analyses", views.AnalysisViewSet, basename="api-analysis")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/jobs/` returns jobs as JSON
- Sending a resume and job number to `/api/analyses/` creates a result
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk - object does not exist` | Use the number of your own resume. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why reuse run_analysis in the API?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
