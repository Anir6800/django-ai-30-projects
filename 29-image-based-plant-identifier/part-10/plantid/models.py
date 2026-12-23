from django.db import models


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


class Plant(models.Model):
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

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.local_name})" if self.local_name else self.name
