"""Public demo only: moves the sample dates forward, so they always look current."""
from datetime import date, timedelta

from django.apps import apps
from django.conf import settings
from django.db.models import DateTimeField, ExpressionWrapper, F

MADE_ON = '2026-12-23'
FIELDS = ['pets.Reminder.due_at', 'pets.Reminder.start_at', 'pets.CareLog.done_at', 'pets.Pet.birth_date']


def refresh():
    marker = settings.TMP / "demo-dates.txt"
    last = date.fromisoformat(marker.read_text() if marker.exists() else MADE_ON)
    move = timedelta(days=(date.today() - last).days)
    if move.days <= 0:
        return
    for path in FIELDS:
        app, model, name = path.split(".")
        table = apps.get_model(app, model)
        if isinstance(table._meta.get_field(name), DateTimeField):
            value = ExpressionWrapper(F(name) + move, output_field=DateTimeField())
            table.objects.exclude(**{name: None}).update(**{name: value})
        else:
            for row in table.objects.exclude(**{name: None}):
                table.objects.filter(pk=row.pk).update(**{name: getattr(row, name) + move})
    marker.write_text(date.today().isoformat())
