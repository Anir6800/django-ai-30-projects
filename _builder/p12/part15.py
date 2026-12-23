from kit import RUN, HOST
from text import K

def code(o):
    o.append(K.M, '''

class Invite(models.Model):
    STATUSES = [("pending", "Waiting"), ("accepted", "Accepted"), ("declined", "Declined")]

    idea = models.ForeignKey(ProjectIdea, on_delete=models.CASCADE, related_name="invites")
    person = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="invites")
    message = models.TextField(max_length=1000)
    score = models.PositiveSmallIntegerField()
    covers = models.JSONField(default=list)
    status = models.CharField(max_length=10, choices=STATUSES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["idea", "person"], name="one_invite_per_person"),
        ]

    def __str__(self):
        return f"{self.idea} to {self.person}"
''')
    o.replace(K.M, '''        """Sample ideas (no owner) plus the user's own ideas."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
''', '''        """Sample ideas (no owner), the user's own ideas and ideas they are invited to."""
        if user.is_authenticated:
            invited = Q(invites__person__user=user)
            return self.filter(Q(owner=None) | Q(owner=user) | invited).distinct()
''')
    o.replace(K.M, '''        """Needed skills that the owner does not have."""
        needed = {skill.name for skill in self.skills.all()}
        profile = Profile.objects.filter(user=self.owner).first()
        have = {skill.name for skill in profile.skills.all()} if profile else set()
        return needed - have
''', '''        """Needed skills that nobody in the team has yet."""
        needed = {skill.name for skill in self.skills.all()}
        team = Profile.objects.filter(Q(user=self.owner) | Q(pk__in=self.members()))
        return needed - set(team.values_list("skills__name", flat=True))

    def members(self):
        """Profiles that accepted an invite."""
        return Profile.objects.filter(invites__idea=self, invites__status="accepted")
''')
    o.run("manage.py", "makemigrations", "teams", "-n", "invite")
    o.write(K.S + "invites.py", '''
"""Sends invites. The web page and the API both use this file."""
from teams.models import Invite, Profile

from .matcher import score_person


class InviteError(Exception):
    """A problem we can explain to the user."""


def send_invite(idea, person, message):
    owner = Profile.objects.filter(user=idea.owner).first()
    if owner is None:
        raise InviteError("Please make your profile first.")
    if not person.is_open or person == owner:
        raise InviteError("This student cannot be invited.")
    if Invite.objects.filter(idea=idea, person=person).exists():
        raise InviteError("You have already invited this student.")
    match = score_person(person, owner, idea.missing_skills())
    return Invite.objects.create(
        idea=idea, person=person, message=message,
        score=match["score"], covers=match["covers"],
    )


def answer_invite(invite, accept):
    """An answered invite cannot be changed by mistake."""
    if invite.status == "pending":
        invite.status = "accepted" if accept else "declined"
        invite.save(update_fields=["status"])
''')
    o.replace(K.F, "import Profile, ProjectIdea\n", "import Invite, Profile, ProjectIdea\n")
    o.append(K.F, '''

class InviteForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Invite
        fields = ["message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 7})}
''')
    V = K.V
    o.replace(V, "import IdeaForm, ProfileForm, SignUpForm\nfrom .models import Profile, ProjectIdea\n", "import IdeaForm, InviteForm, ProfileForm, SignUpForm\nfrom .models import Invite, Profile, ProjectIdea\n")
    o.replace(V, "from .services.matcher import", "from .services.invites import InviteError, answer_invite, send_invite\nfrom .services.matcher import")
    o.replace(V, '''    context = {"idea": idea, "person": person, "match": match}
    if request.method == "POST":
        context["message"], context["source"] = get_message(idea, match)
    return render(request, "teams/invite.html", context)
''', '''    form, source = InviteForm(request.POST or None), None
    if request.POST.get("action") == "suggest":
        message, source = get_message(idea, match)
        form = InviteForm(initial={"message": message})
    elif request.method == "POST" and form.is_valid():
        try:
            send_invite(idea, person, form.cleaned_data["message"])
            messages.success(request, f"Invite sent to {person.name}.")
        except InviteError as error:
            messages.error(request, str(error))
        return redirect("invite_list")
    context = {"idea": idea, "person": person, "match": match, "form": form, "source": source}
    return render(request, "teams/invite.html", context)


@login_required
def invite_list(request):
    invites = Invite.objects.select_related("idea", "person")
    context = {
        "received": invites.filter(person__user=request.user),
        "sent": invites.filter(idea__owner=request.user),
    }
    return render(request, "teams/invite_list.html", context)


@login_required
def invite_answer(request, pk):
    invite = get_object_or_404(Invite, pk=pk, person__user=request.user)
    if request.method == "POST":
        answer_invite(invite, accept=request.POST.get("answer") == "accept")
        messages.success(request, f"Invite {invite.get_status_display().lower()}.")
    return redirect("invite_list")


@login_required
def invite_delete(request, pk):
    invite = get_object_or_404(Invite, pk=pk, idea__owner=request.user)
    if request.method == "POST":
        invite.delete()
        messages.success(request, "Invite removed.")
        return redirect("invite_list")
    return render(request, "teams/confirm_delete.html", {"object": invite})
''')
    K.url(o, "invite", '''
    path("invites/", views.invite_list, name="invite_list"),
    path("invites/<int:pk>/answer/", views.invite_answer, name="invite_answer"),
    path("invites/<int:pk>/delete/", views.invite_delete, name="invite_delete"),
''')
    I = K.T + "invite.html"
    text = (o.root / I).read_text(); s, e = text.index("    <form method"), text.index("  </div>\n</div>\n{% endblock")
    o.replace(I, text[s:e], '''    <form method="post" class="card card-body">
      {% csrf_token %}
      {% if source %}<p class="mb-2">Suggested message {% include "teams/_source.html" %}</p>{% endif %}
      {% include "teams/_fields.html" %}
      <div class="d-flex flex-wrap gap-2">
        <button class="btn btn-outline-secondary" name="action" value="suggest" formnovalidate>Suggest a message</button>
        <button class="btn btn-brand" name="action" value="send">Send invite</button>
      </div>
    </form>
    <p class="small text-secondary mt-2">Read the message and change it before you send it.</p>
''')
    K.page(o, "invite_list.html", "Invites", '''
<h1 class="h3">Invites</h1>
<h2 class="h5 mt-4">Received</h2>
{% for invite in received %}
<div class="card card-body mb-3">
  <div class="d-flex justify-content-between">
    <strong><a href="{% url 'idea_detail' invite.idea.pk %}">{{ invite.idea.title }}</a></strong>
    {% include "teams/_status.html" %}
  </div>
  {{ invite.message|linebreaks }}
  {% if invite.status == "pending" %}
  <form method="post" action="{% url 'invite_answer' invite.pk %}" class="d-flex gap-2">
    {% csrf_token %}
    <button class="btn btn-brand btn-sm" name="answer" value="accept">Accept</button>
    <button class="btn btn-outline-secondary btn-sm" name="answer" value="decline">Decline</button>
  </form>
  {% elif invite.status == "accepted" %}
  <p class="mb-0">Contact of the idea owner: <strong>{{ invite.idea.owner.profile.contact }}</strong></p>
  {% endif %}
</div>
{% empty %}<p>No invites yet. Tick "Show my profile" in your profile, so others can find you.</p>{% endfor %}

<h2 class="h5 mt-4">Sent</h2>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Student</th><th>Idea</th><th>Score</th><th>Answer</th><th>Contact</th><th></th></tr></thead>
    <tbody>
      {% for invite in sent %}
      <tr>
        <td>{{ invite.created_at|date:"d M Y" }}</td>
        <td>{{ invite.person.name }}</td>
        <td>{{ invite.idea.title }}</td>
        <td><strong>{{ invite.score }}%</strong></td>
        <td>{% include "teams/_status.html" %}</td>
        <td>{% if invite.status == "accepted" %}{{ invite.person.contact }}{% else %}Hidden{% endif %}</td>
        <td><a href="{% url 'invite_delete' invite.pk %}">Remove</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="7">No invites sent. Open your idea and choose Find teammates.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>''')
    o.write(K.T + "_status.html", '''
<span class="badge {% if invite.status == 'accepted' %}text-bg-success{% elif invite.status == 'declined' %}text-bg-secondary{% else %}text-bg-warning{% endif %}">
  {{ invite.get_status_display }}
</span>
''')
    o.replace(K.V, '''    team, uncovered = suggest_team(ranked, missing)
    context = {"idea": idea, "missing": sorted(missing), "matches": ranked,
               "team": team, "uncovered": uncovered}
''', '''    team, uncovered = suggest_team(ranked, missing)
    context = {"idea": idea, "missing": sorted(missing), "matches": ranked,
               "team": team, "uncovered": uncovered,
               "invited": set(idea.invites.values_list("person_id", flat=True))}
''')
    o.replace(K.V, '''    people = Profile.objects.filter(is_open=True).exclude(user=request.user)
''', '''    people = Profile.objects.filter(is_open=True).exclude(user=request.user)
    people = people.exclude(pk__in=idea.members())
''')
    o.replace(K.T + "matches.html", '''      <a class="btn btn-brand btn-sm mt-3" href="{% url 'invite' idea.pk match.person.pk %}">Write an invite</a>
''', '''      {% if match.person.pk in invited %}
      <p class="mt-3 mb-0"><span class="badge text-bg-secondary">Already invited</span></p>
      {% else %}
      <a class="btn btn-brand btn-sm mt-3" href="{% url 'invite' idea.pk match.person.pk %}">Write an invite</a>
      {% endif %}
''')
    D = K.T + "idea_detail.html"
    o.replace(D, '''    {% if idea.owner == user %}
''', '''    {% with members=idea.members %}{% if members %}
    <h2 class="h6">Team</h2>
    <p>{% for person in members %}<span class="badge text-bg-success">{{ person.name }}</span> {% endfor %}</p>
    {% endif %}{% endwith %}
    {% if idea.owner == user %}
''')
    o.replace(K.T + "idea_list.html", "{% if idea.owner %}My idea{% else %}Sample{% endif %}", "{% if idea.owner == user %}My idea{% elif idea.owner %}Invited{% else %}Sample{% endif %}")
    K.nav(o, "My profile", "invite_list", "Invites")
    o.replace("teams/admin.py", "import Profile, ProjectIdea, Skill", "import Invite, Profile, ProjectIdea, Skill")
    o.append("teams/admin.py", '''

@admin.register(Invite)
class InviteAdmin(admin.ModelAdmin):
    list_display = ["idea", "person", "score", "status", "created_at"]
    list_filter = ["status"]
''')

LESSON = dict(
    title="Send invites and build the team",
    goal="Save every invite, let the other student accept or decline, and show the final team.",
    outcomes=["Save a status with choices", "Allow only the right person to answer", "Show contact details only after both agree"],
    analogy="An invite is like a wedding card with a reply slip. One person sends it, only the guest can fill in the reply, and the host keeps a list of all answers.",
    concepts=[("Status", "A small word that shows the present step: waiting, accepted or declined."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Unique constraint", "A database rule. Here: one invite for each student and idea.")],
    code=[(K.S + "invites.py", "def send_invite", 13, "Check, then save", ["Every rule is checked before saving.", "`InviteError` carries a message for the user."]),
          (K.V, "def invite_answer", 6, "Only the invited student can answer", ["The search includes `person__user=request.user`.", "The answer is saved only on POST."]),
          (K.M, "def missing_skills", 10, "The team grows", ["Members who accepted are counted now.", "Their skills are no longer missing."])],
    run=RUN, open=f"{HOST}/invites/",
    build=["Create the `Invite` model and migrate.", "Write `services/invites.py`.", "Add a send button to the invite page.", "Write the list, answer and delete views.", "Show the team on the idea page.", "Test with two accounts in two browsers."],
    expected=["A sent invite appears in both accounts", "After Accept, both students see the contact details", "The new teammate's skills are no longer missing"],
    mistakes=[("Sample students never answer", "They are only sample data. Make a second account to test the answers."),
              ("`UNIQUE constraint failed`", "Check for an old invite before you create a new one."),
              ("Everyone can see the phone number", "Print the contact only when the status is accepted.")],
    task=["Create an Invite model with a status.", "Save the message and match score.", "Let the invited student accept or decline.", "Show contact details only after accepting."],
    done=["A second account can accept your invite", "A third account cannot see or answer it"],
    extra="Send an email to the console when an invite is accepted, using Django's console email backend.",
    quiz=[("Who is allowed to answer an invite?", "Only the student who received it."),
          ("Why is the contact hidden at first?", "Both students must agree before private details are shared."),
          ("What does the unique constraint stop?", "Two invites for the same student and idea.")])
