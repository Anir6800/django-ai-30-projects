"""Saves reflections, and lets users take or delete all their data."""
from journal.models import JournalLock, Reflection

from .ai import get_reflection


def save_reflection(entry, allow_ai):
    text, source = get_reflection(entry, allow_ai)
    return Reflection.objects.create(entry=entry, text=text, source=source)


def export_data(user):
    entries = user.entries.prefetch_related("reflections")
    return {
        "username": user.username,
        "entries": [
            {
                "date": entry.date.isoformat(),
                "mood": entry.get_mood_display(),
                "feelings": entry.feeling_names(),
                "text": entry.text,
                "reflections": [
                    {"text": r.text, "source": r.source} for r in entry.reflections.all()
                ],
            }
            for entry in entries
        ],
    }


def delete_data(user):
    """Deletes entries, reflections and the PIN. The login account stays."""
    count = user.entries.count()
    user.entries.all().delete()  # reflections are deleted with their entry
    JournalLock.objects.filter(user=user).delete()
    return count
