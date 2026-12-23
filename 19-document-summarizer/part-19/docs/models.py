from django.conf import settings
from django.db import models
from django.db.models import Q

from .services.summary import percent_shorter


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class DocumentQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample documents (no owner) plus the user's own documents."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Document(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="documents",
        help_text="Empty means a sample document that everyone can see",
    )
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    text = models.TextField(help_text="All the words of the document")
    file = models.FileField(upload_to="documents/", blank=True,
                            help_text="PDF, DOCX or TXT, up to 4 MB")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = DocumentQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title


class Summary(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="summaries"
    )
    document = models.ForeignKey(Document, on_delete=models.CASCADE)
    length = models.CharField(max_length=10)
    points = models.JSONField(default=list)
    keywords = models.JSONField(default=list)
    questions = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    words_before = models.PositiveIntegerField()
    words_after = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "summaries"

    def __str__(self):
        return f"Summary: {self.document.title}"

    @property
    def shorter(self):
        return percent_shorter(self.words_before, self.words_after)
