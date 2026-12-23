# Part 18: Build a REST API

**Project:** Digital Recipe Notebook | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

## Goal

Offer the same features as JSON, so a mobile app or another website can use them.

After this part you can:

- Create serializers
- Create API views with viewsets
- Test the API in the browser

## The idea in simple words

The website is the decorated plate. The API is a steel tiffin with only the food inside. A phone app can take the tiffin and serve it on its own plate.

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
2. Create the folder `notebook/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `notebook/api/__init__.py` | new |
| `notebook/api/serializers.py` | new |
| `notebook/api/urls.py` | new |
| `notebook/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### A recipe with its rows

`notebook/api/serializers.py`

```python
class RecipeSerializer(serializers.ModelSerializer):
    ingredients = IngredientSerializer(many=True, read_only=True)

    class Meta:
        model = Recipe
        fields = ["id", "title", "meal", "servings", "minutes", "steps", "ingredients"]
```

- One serializer can use another one.
- `many=True` because a recipe has many ingredients.

### Read, add, change, delete

`notebook/api/views.py`

```python
class PlannedMealViewSet(viewsets.ModelViewSet):
    serializer_class = PlannedMealSerializer

    def get_queryset(self):
        return self.request.user.planned_meals.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
```

- Only the user's own meals are returned.
- The owner comes from the login, never from the data.

### Automatic URLs

`notebook/api/urls.py`

```python
router = DefaultRouter()
router.register("recipes", views.RecipeViewSet, basename="api-recipe")
router.register("plan", views.PlannedMealViewSet, basename="api-plan")
router.register("shopping", views.ShoppingListViewSet, basename="api-shopping")

urlpatterns = router.urls
```

- The router makes all addresses for us.
- `/api/` shows a list of them.

## Expected output

- `/api/recipes/` returns recipes with their ingredients
- Sending date, meal, recipe and servings to `/api/plan/` plans a meal
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| `Invalid pk - object does not exist` | Use the number of a sample recipe or your own recipe. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What does perform_create do here?

   <details><summary>Answer</summary>It saves the logged-in user as the owner.</details>

3. What does a guest get from our API?

   <details><summary>Answer</summary>403 Forbidden.</details>

---

Next: [Part 19](../part-19/README.md)
