from rest_framework.permissions import BasePermission

from journal.services.lock import is_open


class JournalIsOpen(BasePermission):
    """The PIN protects the API too, not only the web pages."""
    message = "The journal is locked. Open it on the website first."

    def has_permission(self, request, view):
        return is_open(request)
