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
