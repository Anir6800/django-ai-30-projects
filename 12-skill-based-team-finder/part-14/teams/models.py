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
        """Sample ideas (no owner) plus the user's own ideas."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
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
        """Needed skills that the owner does not have."""
        needed = {skill.name for skill in self.skills.all()}
        profile = Profile.objects.filter(user=self.owner).first()
        have = {skill.name for skill in profile.skills.all()} if profile else set()
        return needed - have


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
