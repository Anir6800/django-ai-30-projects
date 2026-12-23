# Part 18: Build a REST API

**Project:** Pet Care Assistant | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `pets/api/`.
3. Write serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in and open `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `pets/api/__init__.py` | new |
| `pets/api/serializers.py` | new |
| `pets/api/urls.py` | new |
| `pets/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Object to JSON

`pets/api/serializers.py`

```python
class ReminderSerializer(serializers.ModelSerializer):
    group = serializers.ReadOnlyField()

    class Meta:
        model = Reminder
        fields = ["id", "pet", "kind", "title", "due_at", "repeat", "group"]
```

- `fields` decides what is visible in the API.
- `group` is Overdue, Today, Next 7 days or Later.

### Is it your pet?

`pets/api/serializers.py`

```python
def validate_pet(self, pet):
    # Without this check, a user could add reminders to a pet of another person.
    if pet.owner != self.context["request"].user:
        raise serializers.ValidationError("This is not your pet.")
    return pet
```

- The number of the pet comes from outside, so we must check it.
- The error becomes a `400` answer.

### Mark as done with the API

`pets/api/views.py`

```python
@action(detail=True, methods=["post"])
def done(self, request, pk=None):
    """POST /api/reminders/5/done/"""
    reminder = self.get_object()
    complete(reminder, timezone.now())
    next_time = None if reminder.done else reminder.due_at
    return Response({"finished": reminder.done, "next": next_time})
```

- `get_object` finds only the user's own reminders.
- It uses the same `complete` function as the web page.

## Expected output

- `/api/pets/` returns only your own pets as JSON
- `/api/reminders/` shows the group of each reminder
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website first, then open the API. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| The list is empty | Sample pets are not in the API. Add your own pet first. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. What is the job of a serializer?

   <details><summary>Answer</summary>It changes objects to JSON and checks incoming data.</details>

3. Why must the API check the owner of the pet?

   <details><summary>Answer</summary>A user could send the number of another person's pet.</details>

---

Next: [Part 19](../part-19/README.md)
