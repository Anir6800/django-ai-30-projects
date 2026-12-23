from django.conf import settings
from django.db import models
from django.db.models import Q

from .services import signs


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class ArticleQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample articles (no owner) plus the user's own articles."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Article(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="articles",
        help_text="Empty means a sample article that everyone can see",
    )
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    source_name = models.CharField(max_length=80, help_text="Who published the story")
    text = models.TextField(max_length=20000, help_text="Up to 20,000 letters")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title


class Report(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports"
    )
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    points = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    pieces = models.JSONField(default=list, help_text="The story, cut at every sign")
    counts = models.JSONField(default=dict, help_text="Number of signs of each kind")
    rate = models.FloatField(help_text="Signs in every 100 words")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Report: {self.article.title}"

    @property
    def sign_count(self):
        return sum(self.counts.values())

    @property
    def level(self):
        return signs.level(self.rate)

    @property
    def rows(self):
        return signs.explain(self.pieces)
