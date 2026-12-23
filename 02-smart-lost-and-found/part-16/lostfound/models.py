from django.conf import settings
from django.db import models
from django.db.models import Q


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
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="items",
        help_text="Empty means a sample item",
    )
    kind = models.CharField(max_length=5, choices=KINDS)
    title = models.CharField(max_length=100, help_text="Example: Blue water bottle")
    category = models.CharField(max_length=20, choices=CATEGORIES)
    colour = models.CharField(max_length=10, choices=COLOURS, help_text="The main colour")
    place = models.ForeignKey(Place, on_delete=models.PROTECT)
    date = models.DateField(help_text="The day it was lost or found")
    description = models.TextField()
    contact = models.CharField(
        max_length=100, blank=True,
        help_text="Phone or email. Other users cannot see this.",
    )
    photo = models.ImageField(
        upload_to="items/", blank=True, help_text="JPG, PNG or WEBP, up to 4 MB",
    )
    photo_hash = models.CharField(max_length=16, blank=True, editable=False)
    returned = models.BooleanField(default=False, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"

    def contact_visible_to(self, user):
        """The owner, and people whose claim was accepted."""
        if self.owner_id is None or not user.is_authenticated:
            return False
        accepted = self.claims.filter(claimant=user, status="accepted")
        return self.owner == user or accepted.exists()


class ClaimQuerySet(models.QuerySet):
    def for_user(self, user):
        """Claims the user sent, and claims on the user's items."""
        return self.filter(Q(claimant=user) | Q(item__owner=user))


class Claim(models.Model):
    STATUSES = [("pending", "Waiting"), ("accepted", "Accepted"), ("rejected", "Rejected")]

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="claims")
    claimant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="claims"
    )
    message = models.TextField(max_length=500)
    score = models.PositiveSmallIntegerField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUSES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ClaimQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["item", "claimant"], name="one_claim_per_user"),
        ]

    def __str__(self):
        return f"{self.claimant} about {self.item.title}"


class Message(models.Model):
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return self.text[:40]
