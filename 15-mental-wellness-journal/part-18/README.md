# Part 18: Build a REST API

**Project:** Mental Wellness Journal | **Day 18 of 20** | Slides: `lesson-18.pptx` | Task: `TASK.txt`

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
2. Create the folder `journal/api/`.
3. Write the permission, serializers, views and URLs.
4. Include the API in `config/urls.py`.
5. Log in, open the journal and visit `/api/`.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `journal/api/__init__.py` | new |
| `journal/api/permissions.py` | new |
| `journal/api/serializers.py` | new |
| `journal/api/urls.py` | new |
| `journal/api/views.py` | new |
| `requirements.txt` | changed |

## Code explained

### Safety in the API too

`journal/api/serializers.py`

```python
def get_needs_help(self, entry):
    """An app that uses this API must show the help contacts when this is true."""
    return needs_help(entry.text)
```

- Every entry says if help contacts must be shown.
- A mobile app does not have to guess.

### The PIN protects the API

`journal/api/permissions.py`

```python
class JournalIsOpen(BasePermission):
    """The PIN protects the API too, not only the web pages."""
    message = "The journal is locked. Open it on the website first."

    def has_permission(self, request, view):
        return is_open(request)
```

- Without this class the PIN could be skipped.
- It is active for every API address.

### Permission for each entry

`journal/api/views.py`

```python
def reflect(self, request, pk=None):
    """Send {"allow_ai": true} only after the user said yes for this entry."""
    try:
        reflection = save_reflection(
            self.get_object(), request.data.get("allow_ai") is True)
    except HelpFirst:
        return Response(HELP)
    return Response(ReflectionSerializer(reflection).data, status=201)
```

- Only a real `true` counts as yes.
- Crisis words return help contacts, never an AI text.

## Expected output

- `/api/entries/` returns your own entries as JSON
- A locked journal answers `403 Forbidden`
- Guests get `403 Forbidden`

![Part 18 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `403 Forbidden` | Log in on the website and type your PIN first, if you use one. |
| `TemplateDoesNotExist: rest_framework/api.html` | Add `rest_framework` to `INSTALLED_APPS`. |
| The PIN works on pages but not in the API | Add `JournalIsOpen` to the default permissions. |

## Quick quiz

1. In which format does our API send data?

   <details><summary>Answer</summary>JSON</details>

2. Why does the API need the PIN check too?

   <details><summary>Answer</summary>Otherwise someone could read the journal through the API.</details>

3. Why must allow_ai be sent for every entry?

   <details><summary>Answer</summary>Consent is given for one entry, not for the full journal.</details>

---

Next: [Part 19](../part-19/README.md)
