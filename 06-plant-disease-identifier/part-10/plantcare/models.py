from django.db import models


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


class Disease(models.Model):
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="diseases")
    name = models.CharField(max_length=100)
    main_sign = models.CharField(
        max_length=10, choices=SIGNS, help_text="What you see first on the leaf",
    )
    signs = models.TextField(help_text="How the leaf looks")
    care = models.TextField(help_text="Safe first steps")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["crop__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.crop})"
