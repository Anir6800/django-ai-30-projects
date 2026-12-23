from django.conf import settings
from django.db import models
from django.db.models import Q


class ReviewQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample reviews (no owner) plus the user's own reviews."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Review(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="reviews",
        help_text="Empty means a sample that everyone can see",
    )
    RATINGS = [(5, "5 - Excellent"), (4, "4 - Good"), (3, "3 - Okay"),
               (2, "2 - Poor"), (1, "1 - Bad")]

    product = models.CharField(max_length=120)
    rating = models.PositiveSmallIntegerField(choices=RATINGS, default=5)
    text = models.TextField("review text")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ReviewQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.product} ({self.rating}/5) #{self.pk}"
