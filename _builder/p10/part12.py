from common import RUN
from text import K


def code(o):
    o = K.ops(o)
    M, V, F = "books/models.py", "books/views.py", "books/forms.py"
    o.append(M, '''

class Reading(models.Model):
    """One book on one user's reading list."""
    STATUS = [("want", "Want to read"), ("reading", "Reading now"), ("finished", "Finished")]
    RATINGS = [(5, "5 - Loved it"), (4, "4 - Good"), (3, "3 - Okay"), (2, "2 - Weak"), (1, "1 - Bad")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="readings"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="readings")
    status = models.CharField(max_length=10, choices=STATUS, default="want")
    rating = models.PositiveSmallIntegerField(choices=RATINGS, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["owner", "book"], name="one_row_per_book"),
        ]

    def __str__(self):
        return f"{self.book}: {self.get_status_display()}"
''')
    o.migration("reading")
    o.replace(F, "import MOODS, Book\n", "import MOODS, Book, Reading\n")
    o.append(F, '''

class ReadingForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reading
        fields = ["status", "rating"]

    def clean(self):
        data = super().clean()
        if data.get("rating") and data.get("status") != "finished":
            raise forms.ValidationError("You can rate a book only after you finish it.")
        return data
''')
    o.replace(V, "import BookForm, SignUpForm\nfrom .models import Book\n", "import BookForm, ReadingForm, SignUpForm\nfrom .models import Book, Reading\n")
    o.replace(V, '''    return render(request, "books/book_detail.html", {"book": book})
''', '''    context = {"book": book}
    if request.user.is_authenticated:
        reading = Reading.objects.filter(owner=request.user, book=book).first()
        context["form"] = ReadingForm(instance=reading)
    return render(request, "books/book_detail.html", context)
''')
    o.append(V, '''

@login_required
def reading_list(request):
    readings = request.user.readings.select_related("book")
    return render(request, "books/reading_list.html", {"readings": readings})


@login_required
def reading_save(request, pk):
    book = get_object_or_404(Book.objects.visible_to(request.user), pk=pk)
    reading = Reading.objects.filter(owner=request.user, book=book).first()
    reading = reading or Reading(owner=request.user, book=book)
    form = ReadingForm(request.POST or None, instance=reading)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your reading list is updated.")
        return redirect("reading_list")
    return render(request, "books/form.html", {"form": form, "heading": book.title})


@login_required
def reading_delete(request, pk):
    reading = get_object_or_404(Reading, pk=pk, owner=request.user)
    if request.method == "POST":
        reading.delete()
        messages.success(request, "Removed from your reading list.")
        return redirect("reading_list")
    return render(request, "books/confirm_delete.html", {"object": reading})
''')
    o.urls("book_delete", 'path("books/<int:pk>/reading/", views.reading_save, name="reading_save")', 'path("reading/", views.reading_list, name="reading_list")', 'path("reading/<int:pk>/delete/", views.reading_delete, name="reading_delete")')
    o.replace("@T@book_detail.html", '''  </div>
</div>
{% endblock %}''', '''  </div>
</div>
{% if form %}
<form method="post" action="{% url 'reading_save' book.pk %}" class="card card-body mt-3">
  {% csrf_token %}
  <h2 class="h5">My reading</h2>
  <div class="row g-2 align-items-end">
    <div class="col-md-4"><label class="form-label" for="id_status">Status</label>{{ form.status }}</div>
    <div class="col-md-4"><label class="form-label" for="id_rating">Rating (after you finish)</label>{{ form.rating }}</div>
    <div class="col-md-4"><button class="btn btn-brand w-100" type="submit">Save to my list</button></div>
  </div>
</form>
{% endif %}
{% endblock %}''')
    o.write("@T@reading_list.html", '''
{% extends "books/base.html" %}

{% block title %}My reading | Book Finder{% endblock %}

{% block content %}
<h1 class="h3">My reading list</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Book</th><th>Status</th><th>Rating</th><th></th></tr></thead>
    <tbody>
      {% for reading in readings %}
      <tr>
        <td><a href="{% url 'book_detail' reading.book.pk %}">{{ reading.book.title }}</a><br>
          <small class="text-secondary">{{ reading.book.author }}</small></td>
        <td>{{ reading.get_status_display }}</td>
        <td>{{ reading.get_rating_display|default:"Not rated" }}</td>
        <td><a class="text-danger" href="{% url 'reading_delete' reading.pk %}">Remove</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="4">Your list is empty. <a href="{% url 'book_list' %}">Choose a book</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.nav("About", "reading_list", "My reading", only_users=True)
    o.replace("books/admin.py", "import Book\n", "import Book, Reading\n")
    o.append("books/admin.py", '''

@admin.register(Reading)
class ReadingAdmin(admin.ModelAdmin):
    list_display = ["book", "owner", "status", "rating"]
''')


LESSON = K.lesson(
    title="Reading history and ratings",
    goal="Let users keep a reading list and rate the books they finished.",
    outcomes=["Connect users and books with a middle table", "Allow only one row per user and book", "Check two form fields together"],
    analogy="A library card shows which books you took and when. It connects one reader with many books. Our Reading table is that card, with stars added.",
    concepts=[("Middle table", "Connects two tables. One reader has many books, and one book has many readers."),
              ("UniqueConstraint", "The database refuses a second row for the same user and book."),
              ("clean()", "Checks fields that depend on each other, such as status and rating.")],
    code=[("books/models.py", "class Meta:\n", 1, "", [])],
    run=RUN, open="http://127.0.0.1:8000/books/1/",
    build=["Create the `Reading` model and migrate.", "Write `ReadingForm` with a `clean` method.", "Write the list, save and delete views and their URLs.", "Add the form to the book page.", "Create `reading_list.html`.", "Add My reading to the menu."],
    expected=["Every book page has a status and a rating", "My reading shows your books and ratings", "Rating a book that is not finished shows an error"],
    mistakes=[("`UNIQUE constraint failed`", "Find the old row first and change it. Do not always create a new one."),
              ("The rating is lost", "Pass `instance=reading` to the form."),
              ("`self.cleaned_data` has no rating", "In `clean()` use `data.get`, because a wrong field is missing.")],
    task=["Create a Reading model with user, book, status and rating.", "Allow only one row for each user and book.", "Accept a rating only for finished books.", "Show the user's own reading list."],
    done=["Saving the same book twice changes the old row", "Another user sees only their own list"],
    extra="Add a short private note to each book on the list.",
    quiz=[("Why do we need a table between User and Book?", "One user reads many books and one book has many readers."),
          ("What does UniqueConstraint do?", "It stops a second row for the same user and book."),
          ("When do we use clean() and not clean_rating()?", "When the rule needs two or more fields.")])
LESSON["code"] = K([
    ("books/models.py", "constraints = [", 3, "One row for each user and book", ["The database itself checks this rule.", "Even a mistake in a view cannot break it."]),
    ("books/forms.py", "class ReadingForm", 10, "A rule for two fields", ["`clean()` runs after the single fields are checked.", "A rating needs the status finished."]),
    ("books/views.py", "def reading_save", 10, "Change or create", ["`first()` gives the old row or None.", "The owner is always the logged-in user."])])
