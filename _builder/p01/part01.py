def code(o):
    o.write("requirements.txt", "Django>=5.2,<5.3\n")
    o.write(".gitignore", "venv/\n__pycache__/\n*.pyc\ndb.sqlite3\nmedia/\nstaticfiles/\n.env\n")
    o.run("-m", "django", "startproject", "config", ".")
    import re
    f = o.root / "config/settings.py"
    f.write_text(re.sub(r"SECRET_KEY = .*", "SECRET_KEY = 'django-insecure-only-for-learning-change-before-deploy'", f.read_text()))
    o.replace("config/settings.py", "TIME_ZONE = 'UTC'", "TIME_ZONE = 'Asia/Kolkata'")

LESSON = dict(
    title="Set up Python and Django",
    goal="Install Django in a virtual environment, create the project and see it running in the browser.",
    outcomes=["Create and activate a virtual environment", "Start a new Django project", "Run the development server"],
    analogy="A Django project is like a new office building. Today we only put up the building and switch on the lights. The rooms (apps) come later.",
    concepts=[("Virtual environment", "A private box of Python packages for one project, so projects do not disturb each other."),
              ("Django", "A Python framework that gives you ready parts for websites: pages, database, login and admin."),
              ("manage.py", "The remote control of your project. You use it to run the server and other commands.")],
    code=[("config/settings.py", "INSTALLED_APPS = [", 8, "The settings file", ["`INSTALLED_APPS` lists the parts Django switches on.", "Admin, login and sessions are already included.", "We will add our own app to this list tomorrow."]),
          ("config/urls.py", "from django.contrib import admin", 6, "The first URL", ["`urlpatterns` connects a web address to code.", "Right now only `/admin/` exists.", "The home address shows Django's rocket page."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py runserver"],
    build=["Make a new folder and open a terminal in it.", "Create and activate the virtual environment (commands are in README.md).", "Run `pip install django`.", "Run `django-admin startproject config .` and do not forget the dot at the end.", "In `config/settings.py`, set `TIME_ZONE = 'Asia/Kolkata'`.", "Run `python manage.py migrate`, then `python manage.py runserver`."],
    expected=["The terminal says `Starting development server at http://127.0.0.1:8000/`", "The browser shows a rocket and `The install worked successfully!`"],
    mistakes=[("`python` is not recognized", "Install Python 3.10 or newer and tick `Add Python to PATH`."),
              ("`No module named django`", "Activate the virtual environment, then install again."),
              ("`That port is already in use`", "Run `python manage.py runserver 8001` instead.")],
    task=["Install Python 3.10 or newer and VS Code.", "Create a virtual environment and install Django.", "Create a Django project named config.", "Set the time zone to Asia/Kolkata.", "Run the server and open it in your browser."],
    done=["The rocket page opens at http://127.0.0.1:8000/", "You can stop the server with Ctrl+C and start it again"],
    extra="Open /admin/ in the browser. Which page do you see, and why can you not log in yet?",
    quiz=[("Why do we use a virtual environment?", "To keep each project's packages separate."),
          ("Which file do we use to run Django commands?", "manage.py"),
          ("Which command starts the server?", "python manage.py runserver")])
