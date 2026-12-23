from django.db import models


class Review(models.Model):
    RATINGS = [(5, "5 - Excellent"), (4, "4 - Good"), (3, "3 - Okay"),
               (2, "2 - Poor"), (1, "1 - Bad")]

    product = models.CharField(max_length=120)
    rating = models.PositiveSmallIntegerField(choices=RATINGS, default=5)
    text = models.TextField("review text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.product} ({self.rating}/5) #{self.pk}"
