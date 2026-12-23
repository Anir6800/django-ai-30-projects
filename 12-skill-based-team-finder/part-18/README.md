# Part 18: Build a REST API

**Project:** Skill-Based Team Finder | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `teams/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `requirements.txt` | changed |
| `teams/api/__init__.py` | new |
| `teams/api/serializers.py` | new |
| `teams/api/urls.py` | new |
| `teams/api/views.py` | new |

## Code explained

### Object to JSON

`teams/api/serializers.py`

```python
class IdeaSerializer(serializers.ModelSerializer):
    skills = serializers.SlugRelatedField("name", many=True, read_only=True)

    class Meta:
        model = ProjectIdea
        fields = ["id", "title", "topic", "summary", "skills", "created_at"]
```

- `fields` decides what is visible in the API.
- `SlugRelatedField` shows skill names, not numbers.

### Send and read invites

`teams/api/views.py`

```python
class InviteViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = InviteSerializer

    def get_queryset(self):
        user = self.request.user
        return Invite.objects.filter(Q(idea__owner=user) | Q(person__user=user))

    def perform_create(self, serializer):
        try:
            serializer.instance = send_invite(**serializer.validated_data)
        except InviteError as error:
            raise ValidationError(str(error))
```

- Only invites you sent or received are returned.
- It uses the same `send_invite` as the web page.

### Automatic URLs

`teams/api/urls.py`

```python
router = DefaultRouter()
router.register("skills", views.SkillViewSet)
router.register("ideas", views.IdeaViewSet, basename="api-idea")
router.register("invites", views.InviteViewSet, basename="api-invite")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/ideas/` returns ideas as JSON
- `/api/ideas/<number>/matches/` returns the ranked students for your idea
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk - object does not exist` | Use the number of your own idea. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why use the same service function in the page and the API?

   <details><summary>Answer</summary>One place for the logic means fewer bugs.</details>

---

Next: [Part 19](../part-19/README.md)
