from django.conf import settings
from django.db import models
from django.db.models import Q


class Crop(models.Model):
    name = models.CharField(max_length=60, unique=True)
    local_name = models.CharField(max_length=60, blank=True, help_text="Example: Tamatar")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


SIGNS = [
    ("brown", "Brown spots or dry areas"),
    ("yellow", "Yellow areas"),
    ("white", "White powder"),
    ("other", "Other signs"),
]


class DiseaseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Shared diseases (no owner) plus the user's own notes."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Disease(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="diseases",
        help_text="Empty means a shared disease that everyone can see",
    )
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="diseases")
    name = models.CharField(max_length=100)
    main_sign = models.CharField(
        max_length=10, choices=SIGNS, help_text="What you see first on the leaf",
    )
    signs = models.TextField(help_text="How the leaf looks")
    care = models.TextField(help_text="Safe first steps")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = DiseaseQuerySet.as_manager()

    class Meta:
        ordering = ["crop__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.crop})"


class LeafPhoto(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="leaves"
    )
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    note = models.CharField(max_length=120, blank=True, help_text="Example: Lower leaf, plant 3")
    photo = models.ImageField(upload_to="leaves/", help_text="JPG, PNG or WEBP, up to 4 MB")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return f"{self.crop} leaf ({self.note})" if self.note else f"{self.crop} leaf"


class Checkup(models.Model):
    RESULTS = [
        ("brown", "Brown areas"), ("yellow", "Yellow areas"), ("white", "White areas"),
        ("none", "No clear sign"), ("unclear", "Photo not clear"),
    ]

    leaf = models.ForeignKey(LeafPhoto, on_delete=models.CASCADE, related_name="checkups")
    sign = models.CharField(max_length=10, choices=RESULTS)
    confidence = models.CharField(max_length=10)
    shares = models.JSONField(default=dict)
    diseases = models.ManyToManyField(Disease, blank=True)
    advice = models.TextField(blank=True)
    advice_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.leaf.crop}: {self.get_sign_display()}"
