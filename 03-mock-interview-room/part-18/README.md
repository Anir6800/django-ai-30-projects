# Part 18: Build a REST API

**Project:** AI Mock Interview Room | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `interview/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `interview/api/__init__.py` | new |
| `interview/api/serializers.py` | new |
| `interview/api/urls.py` | new |
| `interview/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Object to JSON

`interview/api/serializers.py`

```python
class QuestionSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="role.name")

    class Meta:
        model = Question
        fields = ["id", "role", "level", "text", "key_points"]
```

- `fields` decides what is visible in the API.
- `source` shows the role's name, not its number.

### Mark one answer

`interview/api/views.py`

```python
def create(self, request):
    serializer = self.get_serializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    question = serializer.validated_data["question"]
    return Response(score_answer(serializer.validated_data["text"], question.key_points))
```

- Wrong input gives a clear `400` error.
- It uses the same `score_answer` as the web page.

### Automatic URLs

`interview/api/urls.py`

```python
router = DefaultRouter()
router.register("questions", views.QuestionViewSet, basename="api-question")
router.register("interviews", views.InterviewViewSet, basename="api-interview")
router.register("check-answer", views.CheckAnswerViewSet, basename="api-check")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/questions/` returns questions as JSON
- Sending a question number and text to `/api/check-answer/` returns the marks
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk - object does not exist` | Use a question number from `/api/questions/`. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why does the API use the same service functions as the pages?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
