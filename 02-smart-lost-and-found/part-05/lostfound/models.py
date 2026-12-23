from django.db import models


class Place(models.Model):
    name = models.CharField(max_length=60, unique=True)
    area = models.CharField(max_length=60, help_text="Example: Academic block")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


KINDS = [("lost", "Lost"), ("found", "Found")]
CATEGORIES = [
    ("bag", "Bag"), ("bottle", "Bottle"), ("clothing", "Clothing"), ("documents", "ID card or documents"),
    ("electronics", "Electronics"), ("keys", "Keys"), ("wallet", "Wallet"), ("other", "Other"),
]
COLOURS = [
    ("black", "Black"), ("blue", "Blue"), ("brown", "Brown"), ("green", "Green"), ("grey", "Grey or silver"),
    ("pink", "Pink"), ("red", "Red"), ("white", "White"), ("yellow", "Yellow"), ("mixed", "Many colours"),
]


class Item(models.Model):
    kind = models.CharField(max_length=5, choices=KINDS)
    title = models.CharField(max_length=100, help_text="Example: Blue water bottle")
    category = models.CharField(max_length=20, choices=CATEGORIES)
    colour = models.CharField(max_length=10, choices=COLOURS, help_text="The main colour")
    place = models.ForeignKey(Place, on_delete=models.PROTECT)
    date = models.DateField(help_text="The day it was lost or found")
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"
