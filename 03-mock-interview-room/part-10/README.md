# Part 10: Signup, login and logout

**Project:** AI Mock Interview Room | **Day 10 of 20** | Slides: `lesson-10.pptx` | Task: `TASK.txt`

## Goal

Give every student an account and allow only logged-in users to change data.

After this part you can:

- Build a signup page
- Use Django's ready login and logout
- Protect views with login_required

## The idea in simple words

Login is like a college ID card. Anyone can look at the notice board, but only a person with an ID card can enter the lab.

- **Authentication:** Checking who you are.
- **Session:** How the site remembers you after login.
- **Password hashing:** Django saves a scrambled password, never the real one.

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

Open http://127.0.0.1:8000/signup/ in your browser.

## Build it yourself, step by step

1. Include `django.contrib.auth.urls` under `accounts/`.
2. Add the three login settings.
3. Create `SignUpForm` and the `signup` view.
4. Create `registration/login.html`.
5. Add `@login_required` to add, edit and delete.
6. Show Login or Logout in the menu.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `config/urls.py` | changed |
| `interview/forms.py` | changed |
| `interview/templates/interview/base.html` | changed |
| `interview/templates/interview/question_detail.html` | changed |
| `interview/templates/registration/login.html` | new |
| `interview/urls.py` | changed |
| `interview/views.py` | changed |

## Code explained

### Signup view

`interview/views.py`

```python
def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("question_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "interview/form.html", context)
```

- `form.save()` creates the user and hashes the password.
- `login()` logs the new user in immediately.

### Protect a page

`interview/views.py`

```python
@login_required
def question_create(request):
    form = QuestionForm(request.POST or None)
```

- This line sends guests to the login page.
- It must be directly above the function.

### Ready login URLs

`config/urls.py`

```python
urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("interview.urls")),
]
```

- `django.contrib.auth.urls` gives us login and logout.
- We only write `registration/login.html`.

## Expected output

- Signing up logs you in and greets you
- The menu shows your name and Logout
- Guests who open `/questions/add/` go to the login page

![Part 10 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `405 Method Not Allowed` on logout | Logout must be a POST form, not a link. |
| `TemplateDoesNotExist: registration/login.html` | The folder must be named `registration`. |
| After login you see a 404 page | Set `LOGIN_REDIRECT_URL` in settings. |

## Quick quiz

1. What does @login_required do?

   <details><summary>Answer</summary>It sends guests to the login page.</details>

2. Does Django store the real password?

   <details><summary>Answer</summary>No, it stores a hash.</details>

3. Why is logout a POST form?

   <details><summary>Answer</summary>So another website cannot log you out with a simple link.</details>

---

Next: [Part 11](../part-11/README.md)
