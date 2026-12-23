from kit import RUN, HOST
from text import K

def code(o):
    o.replace(K.M, "from django.conf import settings\n", "import secrets\n\nfrom django.conf import settings\nfrom django.contrib.auth.hashers import check_password, make_password\n")
    o.append(K.M, '''

class JournalLock(models.Model):
    """An extra PIN for the journal. Only a hash of the PIN is saved."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lock"
    )
    pin_hash = models.CharField(max_length=200)
    key = models.CharField(max_length=32)  # changes with every new PIN
    wrong_tries = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return f"Lock of user {self.user_id}"

    def set_pin(self, pin):
        self.pin_hash = make_password(pin)
        self.key = secrets.token_hex(16)
        self.wrong_tries = 0

    def pin_is_right(self, pin):
        return check_password(pin, self.pin_hash)
''')
    o.run("manage.py", "makemigrations", "journal", "-n", "journal_lock")
    o.write(K.S + "__init__.py", "")
    o.write(K.S + "lock.py", '''
"""Opens and closes the journal with a PIN."""
import time
from functools import wraps

from django.shortcuts import redirect

from journal.models import JournalLock

MAX_TRIES = 5
LOCK_AFTER = 10 * 60  # seconds without using the journal


def find_lock(user):
    return JournalLock.objects.filter(user=user).first() if user.is_authenticated else None


def is_open(request):
    lock = find_lock(request.user)
    if lock is None:
        return True
    recent = time.time() - request.session.get("last_seen", 0) < LOCK_AFTER
    if request.session.get("open_key") == lock.key and recent:
        request.session["last_seen"] = int(time.time())
        return True
    return False


def open_journal(request, lock):
    request.session["open_key"] = lock.key
    request.session["last_seen"] = int(time.time())


def close_journal(request):
    request.session.pop("open_key", None)


def private_page(view):
    """Write @private_page above a view, and the PIN page is shown first when needed."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_open(request):
            return redirect("unlock")
        return view(request, *args, **kwargs)
    return wrapper
''')
    o.append(K.F, '''

class PinForm(BootstrapMixin, forms.Form):
    pin = forms.RegexField(
        r"^\\d{4,8}$", label="New PIN", widget=forms.PasswordInput,
        help_text="4 to 8 numbers. Do not use your birthday.",
        error_messages={"invalid": "Use 4 to 8 numbers."},
    )
    again = forms.CharField(label="New PIN again", widget=forms.PasswordInput)

    def clean(self):
        data = super().clean()
        if data.get("pin") and data["pin"] != data.get("again"):
            raise forms.ValidationError("The two PINs are not the same.")
        return data


class UnlockForm(BootstrapMixin, forms.Form):
    pin = forms.CharField(label="PIN", max_length=8, widget=forms.PasswordInput)


class PasswordForm(BootstrapMixin, forms.Form):
    """Asks for the account password again before an important step."""
    password = forms.CharField(label="Account password", widget=forms.PasswordInput)

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_password(self):
        if not self.user.check_password(self.cleaned_data["password"]):
            raise forms.ValidationError("This password is not correct.")
        return self.cleaned_data["password"]
''')
    V = K.V
    o.replace(V, "from django.contrib.auth import login\n", "from django.contrib.auth import login, logout\n")
    o.replace(V, "import EntryForm, SignUpForm\nfrom .models import Entry\n", "import EntryForm, PasswordForm, PinForm, SignUpForm, UnlockForm\nfrom .models import Entry, JournalLock\nfrom .services.lock import MAX_TRIES, close_journal, find_lock, open_journal, private_page\n")
    for v in ("list(request)", "detail(request, pk)"):
        o.replace(V, f"def entry_{v}", f"@private_page\ndef entry_{v}")
    for v in ("create(request)", "update(request, pk)", "delete(request, pk)"):
        o.replace(V, f"@login_required\ndef entry_{v}", f"@login_required\n@private_page\ndef entry_{v}")
    o.append(V, '''

@login_required
@private_page
def privacy(request):
    lock = find_lock(request.user)
    form = PinForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        lock = lock or JournalLock(user=request.user)
        lock.set_pin(form.cleaned_data["pin"])
        lock.save()
        open_journal(request, lock)
        messages.success(request, "Your PIN is set.")
        return redirect("privacy")
    return render(request, "journal/privacy.html", {"form": form, "lock": lock})


@login_required
def unlock(request):
    lock = find_lock(request.user)
    if lock is None:
        return redirect("entry_list")
    form = UnlockForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if lock.pin_is_right(form.cleaned_data["pin"]):
            lock.wrong_tries = 0
            lock.save()
            open_journal(request, lock)
            return redirect("entry_list")
        lock.wrong_tries += 1
        lock.save()
        if lock.wrong_tries >= MAX_TRIES:
            lock.wrong_tries = 0
            lock.save()
            logout(request)
            messages.error(request, "Too many wrong PINs. Please log in again.")
            return redirect("login")
        form.add_error("pin", "This PIN is not correct.")
    return render(request, "journal/unlock.html", {"form": form})


@login_required
def lock_now(request):
    if request.method == "POST":
        close_journal(request)
        return redirect("unlock")
    return redirect("entry_list")


@login_required
def remove_pin(request):
    """Also used when the PIN is forgotten, so it asks for the account password."""
    form = PasswordForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        JournalLock.objects.filter(user=request.user).delete()
        messages.success(request, "The PIN is removed.")
        return redirect("privacy")
    context = {"form": form, "heading": "Remove the PIN", "button": "Remove PIN"}
    return render(request, "journal/form.html", context)
''')
    K.url(o, "entry_delete", '''
    path("privacy/", views.privacy, name="privacy"),
    path("unlock/", views.unlock, name="unlock"),
    path("lock/", views.lock_now, name="lock_now"),
    path("remove-pin/", views.remove_pin, name="remove_pin"),
''')
    K.page(o, "privacy.html", "Privacy", '''
<h1 class="h3">Privacy</h1>
<div class="row g-3">
  <div class="col-lg-6">
    <div class="card card-body h-100">
      <h2 class="h5">{% if lock %}Change your PIN{% else %}Add a PIN{% endif %}</h2>
      <p class="text-secondary">Useful when other people sometimes use your phone or laptop.
        The journal closes after 10 minutes without use.</p>
      <form method="post">
        {% csrf_token %}
        {% include "journal/_fields.html" %}
        <button class="btn btn-brand" type="submit">Save PIN</button>
      </form>
    </div>
  </div>
  <div class="col-lg-6">
    <div class="card card-body h-100">
      <h2 class="h5">Your journal is {% if lock %}protected with a PIN{% else %}open after login{% endif %}</h2>
      <ul>
        <li>Only you can read your entries on this website.</li>
        <li>Your PIN and password are saved as a hash, not as plain text.</li>
        <li>The text is not encrypted. The person who runs the server could read the database.</li>
      </ul>
      {% if lock %}
      <form method="post" action="{% url 'lock_now' %}" class="mb-2">
        {% csrf_token %}
        <button class="btn btn-outline-secondary btn-sm">Lock now</button>
      </form>
      <a href="{% url 'remove_pin' %}">Remove the PIN</a>
      {% endif %}
      <!-- data -->
    </div>
  </div>
</div>''')
    K.page(o, "unlock.html", "Locked", '''
<div class="row justify-content-center">
  <div class="col-md-5">
    <h1 class="h3">Your journal is locked</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "journal/_fields.html" %}
      <button class="btn btn-brand" type="submit">Open journal</button>
    </form>
    <p class="mt-3">Forgot your PIN? <a href="{% url 'remove_pin' %}">Use your account password</a></p>
  </div>
</div>''')
    K.nav(o, "Journal", "privacy", "Privacy", start=True)

LESSON = dict(
    title="Privacy lock with a PIN",
    goal="Let users protect the journal with an extra PIN, for example on a shared laptop.",
    outcomes=["Save a PIN as a hash", "Write your own decorator", "Limit wrong tries"],
    analogy="Your login is the front door of the house. The PIN is a small lock on the drawer where the diary is. A guest inside the house still cannot open the drawer.",
    concepts=[("Hash", "A one-way scrambled value. We can check a PIN but not read it."),
              ("Decorator", "A line such as `@private_page` that runs a check before the view."),
              ("Session", "Small data the site keeps for one browser, such as: the drawer is open.")],
    code=[(K.S + "lock.py", "def is_open", 9, "Is the journal open?", ["No lock means it is always open.", "After 10 minutes without use it closes by itself.", "A new PIN changes `key`, so other browsers are locked."]),
          (K.S + "lock.py", "def private_page", 8, "One check for many pages", ["The PIN page opens first when the journal is closed.", "We only write `@private_page` above a view."]),
          (K.V, "lock.wrong_tries += 1", 8, "Stop guessing", ["After 5 wrong PINs the user is logged out.", "Then the account password is needed again."])],
    run=RUN, open=f"{HOST}/privacy/",
    build=["Create the `JournalLock` model and migrate.", "Write `services/lock.py`.", "Add `@private_page` to every journal page.", "Create the privacy, unlock, lock and remove PIN views.", "Test: set a PIN, lock, type a wrong PIN, then the right one."],
    expected=["After Lock now, every journal page asks for the PIN", "Five wrong PINs log you out", "With the account password you can remove a forgotten PIN"],
    mistakes=[("One page still opens without the PIN", "Add `@private_page` above that view too."),
              ("The PIN is readable in the database", "Save `make_password(pin)`, never the PIN itself."),
              ("The page asks for the PIN again and again", "Call `open_journal` after a correct PIN.")],
    task=["Create a form that saves a PIN as a hash.", "Lock all journal pages until the PIN is correct.", "Log the user out after 5 wrong tries.", "Give a safe way to remove a forgotten PIN."],
    done=["/entries/ asks for the PIN after locking", "The PIN is not readable in the database"],
    extra="Let the user choose the lock time: 5, 10 or 30 minutes.",
    quiz=[("Why do we save a hash and not the PIN?", "If someone copies the database, they cannot simply read the PIN."),
          ("What does @private_page do?", "It shows the PIN page first when the journal is locked."),
          ("Why do we limit wrong tries?", "A 4-number PIN has only 10,000 possible values, so guessing must be stopped.")])
