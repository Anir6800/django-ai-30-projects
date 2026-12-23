T = "analyzer/templates/analyzer/"

def code(o):
    M, V = "analyzer/models.py", "analyzer/views.py"
    o.replace(M, "from django.db import models\n", '''from django.conf import settings
from django.db import models
from django.db.models import Q
''')
    o.replace(M, '''class JobDescription(models.Model):
''', '''class JobQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample jobs (no owner) plus the user's own jobs."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class JobDescription(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="jobs",
        help_text="Empty means a sample job that everyone can see",
    )
''')
    o.replace(M, '''    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = JobQuerySet.as_manager()

    class Meta:''')
    o.run("manage.py", "makemigrations", "analyzer", "-n", "job_owner")
    o.replace(V, "JobDescription.objects.all()", "JobDescription.objects.visible_to(request.user)")
    o.replace(V, '''def job_detail(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)''', '''def job_detail(request, pk):
    job = get_object_or_404(JobDescription.objects.visible_to(request.user), pk=pk)''')
    for v in ("update", "delete"):
        o.replace(V, f'''def job_{v}(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)''', f'''def job_{v}(request, pk):
    job = get_object_or_404(JobDescription, pk=pk, owner=request.user)''')
    o.replace(V, '''        job = form.save()
''', '''        job = form.save(commit=False)
        job.owner = request.user
        job.save()
''')
    o.replace(T + "job_detail.html", "{% if user.is_authenticated %}", "{% if job.owner == user %}")
    o.replace(T + "job_list.html", '''        <h2 class="h5 mb-1">{{ job.title }}</h2>
''', '''        <span class="badge {% if job.owner %}text-bg-success{% else %}text-bg-secondary{% endif %} float-end">
          {% if job.owner %}My job{% else %}Sample{% endif %}
        </span>
        <h2 class="h5 mb-1">{{ job.title }}</h2>
''')
    o.replace("analyzer/admin.py", '"company", "created_at"', '"company", "owner", "created_at"')
    S = "analyzer/management/commands/seed_demo.py"
    o.replace(S, 'title=title, company=company, defaults', 'title=title, company=company, owner=None, defaults')

LESSON = dict(
    title="Private data for each user",
    goal="Connect every job to its owner, so users can see and change only their own data.",
    outcomes=["Add a ForeignKey", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
    concepts=[("ForeignKey", "A link from one table to another. One user can have many jobs."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("analyzer/models.py", "class JobQuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample jobs.", "Every page uses this same rule."]),
          ("analyzer/views.py", "def job_create", 8, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("analyzer/views.py", "def job_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the job exists."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/jobs/",
    build=["Add the `owner` field to `JobDescription`.", "Add `JobQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `job_create`.", "Use `owner=request.user` in edit and delete.", "Show a My job or Sample badge."],
    expected=["Sample jobs have a grey badge", "Your own job has a green badge and Edit/Delete buttons", "Another user cannot open your job"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample jobs have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each job.", "Show users only sample jobs and their own jobs.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's job", "Sample jobs cannot be edited by normal users"],
    extra="Add a My jobs page that shows only the user's own jobs.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])
