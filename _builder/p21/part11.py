import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V = "donors/models.py", "donors/views.py"
    o.replace(M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\nfrom django.db.models import Q\n")
    o.replace(M, "class Donor(models.Model):\n    GAPS = [(90, \"90 days (men)\"), (120, \"120 days (women)\")]\n", '''class DonorQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Available donors who agreed to be listed, plus the user's own profile."""
        return self.filter(Q(consent=True, available=True) | Q(owner=user))


class Donor(models.Model):
    GAPS = [(90, "90 days (men)"), (120, "120 days (women)")]

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="donor",
        help_text="Empty means a made-up sample donor",
    )
''')
    o.replace(M, '''        "Show my first name, blood group and area to other users", default=False)
''', '''        "Show my first name, blood group and area to other users", default=False)

    objects = DonorQuerySet.as_manager()
''')
    o.migration("donor_owner")
    o.replace(V, "def donor_list(request):\n    donors = Donor.objects.all()", '@login_required\ndef donor_list(request):\n    donors = Donor.objects.visible_to(request.user).select_related("area")')
    o.replace(V, "def donor_detail(request, pk):\n    donor = get_object_or_404(Donor, pk=pk)", "@login_required\ndef donor_detail(request, pk):\n    donor = get_object_or_404(Donor.objects.visible_to(request.user), pk=pk)")
    for v in ("update", "delete"):
        o.replace(V, f"def donor_{v}(request, pk):\n    donor = get_object_or_404(Donor, pk=pk)", f"def donor_{v}(request, pk):\n    donor = get_object_or_404(Donor, pk=pk, owner=request.user)")
    o.replace(V, '''def donor_create(request):
    form''', '''def donor_create(request):
    mine = Donor.objects.filter(owner=request.user).first()
    if mine:  # one account has only one donor profile
        return redirect("donor_update", pk=mine.pk)
    form''')
    o.replace(V, "        donor = form.save()\n", "        donor = form.save(commit=False)\n        donor.owner = request.user\n        donor.save()\n")
    o.replace("@T@donor_detail.html", "{% if user.is_authenticated %}", "{% if donor.owner == user %}")
    o.replace("@T@donor_detail.html", "<li>Phone: hidden until the donor accepts a request</li>", '''<li>
        Phone:
        {% if donor.owner == user %}{{ donor.phone }} (only you can see this)
        {% else %}hidden until the donor accepts a request{% endif %}
      </li>''')
    o.replace("@T@donor_list.html", '''        <p class="text-secondary mb-2">{{ donor.area }}</p>
''', '''        <p class="text-secondary mb-2">{{ donor.area }}</p>
        {% if donor.owner == user %}<span class="badge text-bg-success">My profile</span>
        {% elif not donor.owner %}<span class="badge text-bg-secondary">Sample</span>{% endif %}
''')
    o.replace("@T@donor_list.html", '">Become a donor</a>', '">My donor profile</a>')
    o.replace("donors/admin.py", '"last_donation", "available"]', '"owner", "last_donation", "available"]')

LESSON = k.t(dict(
    title="Privacy: who can see what",
    goal="Connect a donor profile to its owner, and show other people only what the donor agreed to.",
    outcomes=["Use a OneToOneField", "Filter data by permission", "Stop users from editing other people's data"],
    analogy="A donor is like a person who puts a card on the hospital notice board. The card says O+ and Maninagar. The phone number stays with the clerk.",
    concepts=[("OneToOneField", "A link where one account has only one donor profile."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("donors/models.py", "class DonorQuerySet", 4, "One rule, used everywhere", ["Only donors with permission are listed.", "`|` means OR, so you always see your own profile."]),
          ("donors/views.py", "def donor_create", 14, "One profile for each user", ["If a profile exists, we open the edit page.", "`commit=False` lets us set the owner before saving.", "The owner comes from the login, never from the form."]),
          ("donors/views.py", "def donor_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404 page."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/donors/",
    build=["Add the `owner` field to `Donor`.", "Add `DonorQuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `donor_create`.", "Use `owner=request.user` in edit and delete.", "Add `@login_required` to the list and detail pages."],
    expected=["Guests must log in to see donors", "Only you can see your phone number", "A donor who turns off `I can donate now` disappears from the list"],
    mistakes=[("`UNIQUE constraint failed: donors_donor.owner_id`", "One user cannot have two profiles. Open the edit page instead."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each donor.", "List only donors who gave permission and are available.", "Allow only the owner to see the phone, edit or delete.", "Test with two different accounts."],
    done=["User B cannot see the phone of user A", "User B gets a 404 on user A's edit page"],
    extra="Add a page with one button that turns `I can donate now` on or off.",
    quiz=[("ForeignKey or OneToOneField: which one allows only one profile per user?", "OneToOneField."),
          ("Why must a guest log in to see donors?", "Blood group is health data, so we do not show it to the whole internet."),
          ("Is hiding the phone in the template enough?", "It hides it on the page, but views and the API must follow the same rule.")]))
