def code(o):
    o.run("manage.py", "startapp", "analyzer")
    o.replace("config/settings.py", "    'django.contrib.staticfiles',\n", "    'django.contrib.staticfiles',\n    'analyzer',\n")
    o.write("analyzer/views.py", '''
from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Resume Skill-Gap Analyzer</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find your missing skills.</p>")
''')
    o.write("analyzer/urls.py", '''
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
]
''')
    o.write("config/urls.py", '''
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("analyzer.urls")),
]
''')

LESSON = dict(
    title="Create an app, URLs and views",
    goal="Create the analyzer app and show your own text on two web pages.",
    outcomes=["Create a Django app", "Write a simple view function", "Connect a URL to a view"],
    analogy="Think of a restaurant. The URL is the order, urls.py is the waiter who carries it to the right cook, and the view is the cook who prepares the reply.",
    concepts=[("App", "One part of the project that does one job. Ours is called analyzer."),
              ("View", "A Python function that receives a request and returns a response."),
              ("URL pattern", "A rule that says which view answers which address.")],
    code=[("analyzer/views.py", "from django.http", 9, "Two small views", ["Every view receives `request`.", "`HttpResponse` sends text or HTML back.", "The function name can be anything clear."]),
          ("analyzer/urls.py", "from django.urls", 8, "The app's URLs", ["An empty string `\"\"` means the home page.", "`name` lets us refer to a URL without typing its address."]),
          ("config/urls.py", "from django.contrib", 7, "Join the app to the project", ["`include` sends all other addresses to our app.", "Without this line, our pages are never found."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py runserver"],
    build=["Run `python manage.py startapp analyzer`.", "Add `'analyzer'` to `INSTALLED_APPS` in `config/settings.py`.", "Write the two views in `analyzer/views.py`.", "Create `analyzer/urls.py` with two paths.", "Include it in `config/urls.py`."],
    expected=["`/` shows the project name as a heading", "`/about/` shows a short description"],
    mistakes=[("Rocket page is still showing", "Check that `config/urls.py` includes `analyzer.urls`."),
              ("`Page not found (404)` for /about/", "Check the spelling and the last slash in `about/`."),
              ("`module has no attribute 'about'`", "Save `views.py` and check the function name.")],
    task=["Create an app named analyzer and register it.", "Write a home view and an about view.", "Give each view its own URL.", "Test both pages in the browser."],
    done=["/ shows your heading", "/about/ shows your description"],
    extra="Add a /contact/ page that shows your name and college.",
    quiz=[("What does a view return?", "A response, for example an HttpResponse."),
          ("Where do we register a new app?", "In INSTALLED_APPS in settings.py."),
          ("What does include() do?", "It connects the app's URL list to the project.")])
