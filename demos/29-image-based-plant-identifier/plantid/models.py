from django.conf import settings
from django.db import models
from django.db.models import Q


class PlantType(models.Model):
    name = models.CharField(max_length=40, unique=True, help_text="Example: Herb")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


SHAPES = [
    ("oval", "Oval, like an egg"), ("heart", "Heart"), ("long", "Long and narrow"),
    ("feather", "Many small leaves on one stem"), ("hand", "Like an open hand"),
]
EDGES = [("smooth", "Smooth"), ("toothed", "Small teeth"), ("spiny", "Sharp spines")]
SIZES = [("small", "Up to 6 cm"), ("medium", "6 to 15 cm"), ("large", "More than 15 cm")]
SMELLS = [("yes", "Pleasant smell"), ("no", "No special smell")]
COLOURS = [("dark", "Dark green"), ("light", "Light green"), ("other", "Another colour")]


class PlantQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Shared plants (no owner) plus the user's own plants."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Plant(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="plants",
        help_text="Empty means a shared plant that everyone can see",
    )
    name = models.CharField(max_length=80)
    local_name = models.CharField(max_length=80, blank=True, help_text="Example: Gudhal")
    plant_type = models.ForeignKey(PlantType, on_delete=models.PROTECT, related_name="plants")
    leaf_shape = models.CharField(max_length=10, choices=SHAPES)
    leaf_edge = models.CharField(max_length=10, choices=EDGES)
    leaf_size = models.CharField(max_length=10, choices=SIZES, help_text="Length of one leaf")
    leaf_smell = models.CharField(max_length=5, choices=SMELLS, help_text="When you rub it")
    leaf_colour = models.CharField(max_length=10, choices=COLOURS)
    care = models.TextField(help_text="Light, water and other tips")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PlantQuerySet.as_manager()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.local_name})" if self.local_name else self.name


NOT_SURE = [("", "Not sure")]


class LeafPhoto(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="leaves"
    )
    photo = models.ImageField(upload_to="leaves/", help_text="JPG, PNG or WEBP, up to 4 MB")
    leaf_shape = models.CharField(max_length=10, choices=NOT_SURE + SHAPES, blank=True)
    leaf_edge = models.CharField(max_length=10, choices=NOT_SURE + EDGES, blank=True)
    leaf_size = models.CharField(
        max_length=10, choices=NOT_SURE + SIZES, blank=True, help_text="Measure with a ruler",
    )
    leaf_smell = models.CharField(
        max_length=5, choices=NOT_SURE + SMELLS, blank=True,
        help_text="Rub only plants that you know are safe to touch",
    )
    note = models.CharField(max_length=100, blank=True, help_text="Example: Near the college gate")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return self.note or "Leaf photo"


class Identification(models.Model):
    CONFIDENCE = [("good", "Good"), ("fair", "Fair"), ("low", "Low")]

    leaf = models.ForeignKey(LeafPhoto, on_delete=models.CASCADE, related_name="results")
    leaf_colour = models.CharField(max_length=10, choices=COLOURS, blank=True)
    confidence = models.CharField(max_length=5, choices=CONFIDENCE)
    opinion = models.TextField(blank=True)
    opinion_source = models.CharField(max_length=10, default="demo")
    chosen_plant = models.ForeignKey(
        Plant, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Result for {self.leaf}"


class Match(models.Model):
    """One of the three closest plants in a result."""

    result = models.ForeignKey(Identification, on_delete=models.CASCADE, related_name="matches")
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField()
    reasons = models.CharField(max_length=60)

    class Meta:
        ordering = ["-score", "id"]
