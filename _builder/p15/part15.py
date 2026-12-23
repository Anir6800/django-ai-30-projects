from kit import RUN, HOST
from text import K

def code(o):
    o.append(K.M, '''

class Reflection(models.Model):
    entry = models.ForeignKey(Entry, on_delete=models.CASCADE, related_name="reflections")
    text = models.TextField()
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Reflection {self.pk}"
''')
    o.run("manage.py", "makemigrations", "journal", "-n", "reflection")
    o.write(K.S + "data.py", '''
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
''')
    V = K.V
    o.replace(V, "from django.shortcuts", "from django.http import JsonResponse\nfrom django.shortcuts")
    o.replace(V, "import HelpFirst, ai_ready, get_reflection\n", "import HelpFirst, ai_ready\nfrom .services.data import delete_data, export_data, save_reflection\n")
    o.replace(V, '''            context["text"], context["source"] = get_reflection(
                entry, allow_ai=form.cleaned_data["allow_ai"])
        except HelpFirst:
            return redirect("entry_detail", pk=entry.pk)
''', '''            save_reflection(entry, allow_ai=form.cleaned_data["allow_ai"])
        except HelpFirst:
            pass  # the entry page shows the help contacts
        return redirect("entry_detail", pk=entry.pk)
''')
    o.append(V, '''

@login_required
@private_page
def export(request):
    response = JsonResponse(export_data(request.user), json_dumps_params={"indent": 2})
    response["Content-Disposition"] = 'attachment; filename="my-journal.json"'
    return response


@login_required
@private_page
def delete_all(request):
    form = PasswordForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        count = delete_data(request.user)
        messages.success(request, f"Everything is deleted ({count} entries). Your login still works.")
        return redirect("privacy")
    context = {"form": form, "heading": "Delete all my journal data", "button": "Delete everything",
               "intro": "All entries, reflections and the PIN will be deleted. This cannot be undone."}
    return render(request, "journal/form.html", context)
''')
    K.url(o, "remove_pin", '''
    path("export/", views.export, name="export"),
    path("delete-all/", views.delete_all, name="delete_all"),
''')
    R = K.T + "reflect.html"
    text = (o.root / R).read_text(); s, e = text.index("{% if text %}"), text.index("<form method")
    o.replace(R, text[s:e], "")
    D = K.T + "entry_detail.html"
    o.replace(D, '''{% if activities %}
''', '''{% if not needs_help %}{% for reflection in entry.reflections.all %}
<div class="card card-body mt-3">
  <h2 class="h6">Reflection {% include "journal/_source.html" with source=reflection.source %}</h2>
  {{ reflection.text|linebreaks }}
</div>
{% endfor %}{% endif %}
{% if activities %}
''')
    o.replace(K.T + "privacy.html", "      <!-- data -->\n", '''      <hr>
      <h2 class="h5">Your data belongs to you</h2>
      <p><a class="btn btn-outline-secondary btn-sm" href="{% url 'export' %}">Download my journal</a>
        <a class="btn btn-outline-danger btn-sm" href="{% url 'delete_all' %}">Delete all my data</a></p>
''')

LESSON = dict(
    title="Save, export and delete",
    goal="Save reflections with their entry, and give users full control: download everything or delete everything.",
    outcomes=["Save linked rows", "Create a file download", "Delete personal data safely"],
    analogy="When you leave a hostel, you can pack all your things and take them with you, and the room is cleaned. A good app gives you the same choice with your data.",
    concepts=[("Export", "The user can download a copy of all their data."),
              ("CASCADE", "When an entry is deleted, its reflections are deleted too."),
              ("Content-Disposition", "A header that tells the browser to save the answer as a file.")],
    code=[(K.S + "data.py", "def save_reflection", 3, "One function for the full job", ["Safety check, permission and answer are in `get_reflection`.", "Pages and later the API use this same function."]),
          (K.V, "def export", 4, "Download as a file", ["`JsonResponse` turns the dictionary into JSON.", "The header gives the file its name."]),
          (K.S + "data.py", "def delete_data", 6, "Delete everything", ["Only the data of this user is deleted.", "The page asks for the account password first."])],
    run=RUN, open=f"{HOST}/privacy/",
    build=["Create the `Reflection` model and migrate.", "Write `services/data.py`.", "Save the reflection and show it under the entry.", "Add the export page.", "Add the delete page with a password check."],
    expected=["A saved reflection stays under its entry", "Download gives a file `my-journal.json` with all entries", "Delete all removes every entry after the password"],
    mistakes=[("`no such table: journal_reflection`", "Run `makemigrations` and `migrate`."),
              ("The file opens in the browser", "Add the `Content-Disposition` header with `attachment`."),
              ("Another user's entries are in the file", "Start from `user.entries`, not from `Entry.objects.all()`.")],
    task=["Create a Reflection model linked to an entry.", "Show saved reflections on the entry page.", "Create a download with all data of the user.", "Create a page that deletes everything after a password check."],
    done=["The downloaded file has only your own entries", "After deleting, the journal is empty"],
    extra="Add a second download as a plain text file that is easy to print.",
    quiz=[("What does CASCADE mean?", "When the parent row is deleted, its linked rows are deleted too."),
          ("Why do we ask for the password before deleting?", "So nobody else at the same computer can delete the journal."),
          ("Why should users be able to export their data?", "It belongs to them, and they may want to keep it or move it.")])
