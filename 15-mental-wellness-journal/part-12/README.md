# Part 12: Privacy lock with a PIN

**Project:** Mental Wellness Journal | **Day 12 of 20** | Slides: `lesson-12.pptx` | Task: `TASK.txt`

## Goal

Let users protect the journal with an extra PIN, for example on a shared laptop.

After this part you can:

- Save a PIN as a hash
- Write your own decorator
- Limit wrong tries

## The idea in simple words

Your login is the front door of the house. The PIN is a small lock on the drawer where the diary is. A guest inside the house still cannot open the drawer.

- **Hash:** A one-way scrambled value. We can check a PIN but not read it.
- **Decorator:** A line such as `@private_page` that runs a check before the view.
- **Session:** Small data the site keeps for one browser, such as: the drawer is open.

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

Open http://127.0.0.1:8000/privacy/ in your browser.

## Build it yourself, step by step

1. Create the `JournalLock` model and migrate.
2. Write `services/lock.py`.
3. Add `@private_page` to every journal page.
4. Create the privacy, unlock, lock and remove PIN views.
5. Test: set a PIN, lock, type a wrong PIN, then the right one.

## Files in this part

| File | Status |
|---|---|
| `journal/forms.py` | changed |
| `journal/migrations/0003_journal_lock.py` | new |
| `journal/models.py` | changed |
| `journal/services/__init__.py` | new |
| `journal/services/lock.py` | new |
| `journal/templates/journal/base.html` | changed |
| `journal/templates/journal/privacy.html` | new |
| `journal/templates/journal/unlock.html` | new |
| `journal/urls.py` | changed |
| `journal/views.py` | changed |

## Code explained

### Is the journal open?

`journal/services/lock.py`

```python
def is_open(request):
    lock = find_lock(request.user)
    if lock is None:
        return True
    recent = time.time() - request.session.get("last_seen", 0) < LOCK_AFTER
    if request.session.get("open_key") == lock.key and recent:
        request.session["last_seen"] = int(time.time())
        return True
    return False
```

- No lock means it is always open.
- After 10 minutes without use it closes by itself.
- A new PIN changes `key`, so other browsers are locked.

### One check for many pages

`journal/services/lock.py`

```python
def private_page(view):
    """Write @private_page above a view, and the PIN page is shown first when needed."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_open(request):
            return redirect("unlock")
        return view(request, *args, **kwargs)
    return wrapper
```

- The PIN page opens first when the journal is closed.
- We only write `@private_page` above a view.

### Stop guessing

`journal/views.py`

```python
lock.wrong_tries += 1
lock.save()
if lock.wrong_tries >= MAX_TRIES:
    lock.wrong_tries = 0
    lock.save()
    logout(request)
    messages.error(request, "Too many wrong PINs. Please log in again.")
    return redirect("login")
```

- After 5 wrong PINs the user is logged out.
- Then the account password is needed again.

## Expected output

- After Lock now, every journal page asks for the PIN
- Five wrong PINs log you out
- With the account password you can remove a forgotten PIN

![Part 12 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| One page still opens without the PIN | Add `@private_page` above that view too. |
| The PIN is readable in the database | Save `make_password(pin)`, never the PIN itself. |
| The page asks for the PIN again and again | Call `open_journal` after a correct PIN. |

## Quick quiz

1. Why do we save a hash and not the PIN?

   <details><summary>Answer</summary>If someone copies the database, they cannot simply read the PIN.</details>

2. What does @private_page do?

   <details><summary>Answer</summary>It shows the PIN page first when the journal is locked.</details>

3. Why do we limit wrong tries?

   <details><summary>Answer</summary>A 4-number PIN has only 10,000 possible values, so guessing must be stopped.</details>

---

Next: [Part 13](../part-13/README.md)
