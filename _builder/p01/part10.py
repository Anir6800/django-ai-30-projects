T = "analyzer/templates/"

def code(o):
    o.replace("config/urls.py", '''    path("", include("analyzer.urls")),''', '''    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("analyzer.urls")),''')
    o.append("config/settings.py", '''
# Login settings
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'job_list'
LOGOUT_REDIRECT_URL = 'home'
''')
    o.replace("analyzer/forms.py", "from django import forms\n", "from django import forms\nfrom django.contrib.auth.forms import UserCreationForm\n")
    o.append("analyzer/forms.py", '''

class SignUpForm(BootstrapMixin, UserCreationForm):
    pass
''')
    o.replace("analyzer/views.py", "from django.contrib import messages\n", "from django.contrib import messages\nfrom django.contrib.auth import login\nfrom django.contrib.auth.decorators import login_required\n")
    o.replace("analyzer/views.py", "import JobForm\n", "import JobForm, SignUpForm\n")
    for v in ("job_create(request)", "job_update(request, pk)", "job_delete(request, pk)"):
        o.replace("analyzer/views.py", f"def {v}", f"@login_required\ndef {v}")
    o.replace("analyzer/views.py", '''def job_list(request):''', '''def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("job_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "analyzer/form.html", context)


def job_list(request):''')
    o.replace("analyzer/urls.py", '''name="about"),
''', '''name="about"),
    path("signup/", views.signup, name="signup"),
''')
    o.write(T + "registration/login.html", '''
{% extends "analyzer/base.html" %}

{% block title %}Login | Skill-Gap Analyzer{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-md-5">
    <h1 class="h3">Login</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      <input type="hidden" name="next" value="{{ next }}">
      {% if form.errors %}
        <div class="alert alert-danger">Wrong username or password.</div>
      {% endif %}
      <label class="form-label" for="id_username">Username</label>
      <input class="form-control mb-3" id="id_username" name="username" autocomplete="username" required>
      <label class="form-label" for="id_password">Password</label>
      <input class="form-control mb-3" id="id_password" name="password" type="password"
             autocomplete="current-password" required>
      <button class="btn btn-brand" type="submit">Login</button>
    </form>
    <p class="mt-3">New here? <a href="{% url 'signup' %}">Create an account</a></p>
  </div>
</div>
{% endblock %}
''')
    o.replace(T + "analyzer/base.html", '''About</a></li>
        </ul>
''', '''About</a></li>
        </ul>
        {% if user.is_authenticated %}
          <span class="navbar-text me-3">Hi, {{ user.username }}</span>
          <form method="post" action="{% url 'logout' %}">
            {% csrf_token %}
            <button class="btn btn-outline-light btn-sm" type="submit">Logout</button>
          </form>
        {% else %}
          <a class="btn btn-outline-light btn-sm me-2" href="{% url 'login' %}">Login</a>
          <a class="btn btn-light btn-sm" href="{% url 'signup' %}">Sign up</a>
        {% endif %}
''')
    J = T + "analyzer/job_detail.html"
    o.replace(J, '''    <a class="btn btn-outline-secondary btn-sm"''', '''    {% if user.is_authenticated %}
    <a class="btn btn-outline-secondary btn-sm"''')
    o.replace(J, '''">Delete</a>
''', '''">Delete</a>
    {% endif %}
''')

LESSON = dict(
    title="Signup, login and logout",
    goal="Give every student an account and allow only logged-in users to change data.",
    outcomes=["Build a signup page", "Use Django's ready login and logout", "Protect views with login_required"],
    analogy="Login is like a college ID card. Anyone can look at the notice board, but only a person with an ID card can enter the lab.",
    concepts=[("Authentication", "Checking who you are."),
              ("Session", "How the site remembers you after login."),
              ("Password hashing", "Django saves a scrambled password, never the real one.")],
    code=[("analyzer/views.py", "def signup", 9, "Signup view", ["`form.save()` creates the user and hashes the password.", "`login()` logs the new user in immediately."]),
          ("analyzer/views.py", "@login_required", 3, "Protect a page", ["This line sends guests to the login page.", "It must be directly above the function."]),
          ("config/urls.py", "urlpatterns", 5, "Ready login URLs", ["`django.contrib.auth.urls` gives us login and logout.", "We only write `registration/login.html`."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/signup/",
    build=["Include `django.contrib.auth.urls` under `accounts/`.", "Add the three login settings.", "Create `SignUpForm` and the `signup` view.", "Create `registration/login.html`.", "Add `@login_required` to add, edit and delete.", "Show Login or Logout in the menu."],
    expected=["Signing up logs you in and greets you", "The menu shows your name and Logout", "Guests who open `/jobs/add/` go to the login page"],
    mistakes=[("`405 Method Not Allowed` on logout", "Logout must be a POST form, not a link."),
              ("`TemplateDoesNotExist: registration/login.html`", "The folder must be named `registration`."),
              ("After login you see a 404 page", "Set `LOGIN_REDIRECT_URL` in settings.")],
    task=["Create a signup page.", "Create a login page and a logout button.", "Allow only logged-in users to add, edit or delete jobs.", "Show the username in the menu."],
    done=["You can sign up, log out and log in again", "A guest cannot open /jobs/add/"],
    extra="Add an email field to the signup form.",
    quiz=[("What does @login_required do?", "It sends guests to the login page."),
          ("Does Django store the real password?", "No, it stores a hash."),
          ("Why is logout a POST form?", "So another website cannot log you out with a simple link.")])
