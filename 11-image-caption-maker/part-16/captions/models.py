from django.conf import settings
from django.db import models
from django.db.models import Q


class Topic(models.Model):
    name = models.CharField(max_length=40, unique=True)
    hashtags = models.CharField(max_length=200, help_text="Example: #travel #trip")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


MOODS = [("happy", "Happy"), ("calm", "Calm"), ("funny", "Funny"), ("proud", "Proud")]


class PostQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample posts (no owner) plus the user's own posts."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Post(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="posts",
        help_text="Empty means a sample post that everyone can see",
    )
    title = models.CharField(max_length=80, help_text="Example: Sunset on the hill")
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT)
    mood = models.CharField(max_length=10, choices=MOODS)
    photo = models.ImageField(
        upload_to="posts/", blank=True, help_text="JPG, PNG or WEBP, up to 4 MB",
    )
    caption = models.TextField(blank=True, max_length=300)
    hashtags = models.CharField(blank=True, max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title


class Suggestion(models.Model):
    SOURCES = [("demo", "Demo mode"), ("gemini", "Gemini AI")]

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="suggestions")
    mood = models.CharField(max_length=10, choices=MOODS)
    facts = models.JSONField(default=dict)
    captions = models.JSONField(default=list)
    hashtags = models.JSONField(default=list)
    source = models.CharField(max_length=10, choices=SOURCES, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Captions for {self.post.title}"
