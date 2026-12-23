from django.conf import settings
from django.db import models
from django.db.models import Q


class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class IdeaQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample ideas (no owner), the user's own ideas and ideas they are invited to."""
        if user.is_authenticated:
            invited = Q(invites__person__user=user)
            return self.filter(Q(owner=None) | Q(owner=user) | invited).distinct()
        return self.filter(owner=None)


class ProjectIdea(models.Model):
    TOPICS = [
        ("web", "Web"), ("mobile", "Mobile apps"), ("ai", "AI and data"),
        ("games", "Games"), ("health", "Health"), ("education", "Education"),
        ("green", "Environment"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="ideas",
        help_text="Empty means a sample idea that everyone can see",
    )
    title = models.CharField(max_length=120)
    topic = models.CharField(max_length=20, choices=TOPICS)
    summary = models.TextField(help_text="What will you build, and who will use it?")
    skills = models.ManyToManyField(
        Skill, related_name="ideas", verbose_name="Skills needed")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = IdeaQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title

    def missing_skills(self):
        """Needed skills that nobody in the team has yet."""
        needed = {skill.name for skill in self.skills.all()}
        team = Profile.objects.filter(Q(user=self.owner) | Q(pk__in=self.members()))
        return needed - set(team.values_list("skills__name", flat=True))

    def members(self):
        """Profiles that accepted an invite."""
        return Profile.objects.filter(invites__idea=self, invites__status="accepted")


class Profile(models.Model):
    DAYS = [
        ("mon", "Monday"), ("tue", "Tuesday"), ("wed", "Wednesday"), ("thu", "Thursday"),
        ("fri", "Friday"), ("sat", "Saturday"), ("sun", "Sunday"),
    ]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    name = models.CharField(max_length=80, help_text="Other students will see this name")
    course = models.CharField(max_length=80, help_text="Example: Second year, Computer Science")
    about = models.TextField(max_length=300, blank=True)
    skills = models.ManyToManyField(Skill, related_name="profiles", verbose_name="My skills")
    interests = models.JSONField(default=list)
    free_days = models.JSONField(default=list)
    contact = models.CharField(
        max_length=120, help_text="Email or phone. Only teammates can see it.",
    )
    is_open = models.BooleanField(
        "Show my profile to students who look for a team", default=False
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def interest_names(self):
        return [label for key, label in ProjectIdea.TOPICS if key in self.interests]

    def day_names(self):
        return [label for key, label in self.DAYS if key in self.free_days]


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
