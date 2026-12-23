from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class Category(models.Model):
    name = models.CharField(max_length=40, unique=True, help_text="Example: Books")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


CONDITIONS = [("new", "Like new"), ("good", "Good"), ("used", "Used a lot")]


PRODUCT_STATUSES = [("available", "Available"), ("reserved", "Reserved"), ("sold", "Sold")]


class Product(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="products",
        help_text="Empty means a sample product",
    )
    title = models.CharField(max_length=80, help_text="Example: Gear bicycle, 26 inch")
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    condition = models.CharField(max_length=5, choices=CONDITIONS)
    age_years = models.PositiveSmallIntegerField(
        "Age in years", validators=[MaxValueValidator(30)],
        help_text="0 means less than one year",
    )
    original_price = models.PositiveIntegerField(
        "Price when new", validators=[MinValueValidator(1)], help_text="In rupees",
    )
    price = models.PositiveIntegerField(
        "Your price", validators=[MinValueValidator(1)], help_text="In rupees",
    )
    area = models.CharField(max_length=60, help_text="Example: Andheri East. Not your full address")
    description = models.TextField(blank=True, max_length=1000)
    contact = models.CharField(
        max_length=80, blank=True,
        help_text="Phone or email. Only a buyer whose offer is accepted can see it.",
    )
    status = models.CharField(
        max_length=10, choices=PRODUCT_STATUSES, default="available", editable=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title

    def similar(self):
        """Other products of the same category."""
        return Product.objects.filter(category=self.category).exclude(pk=self.pk)


class ProductPhoto(models.Model):
    MAX_PER_PRODUCT = 4

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="photos")
    photo = models.ImageField(upload_to="products/", help_text="JPG, PNG or WEBP, up to 4 MB")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"Photo of {self.product}"


class OfferQuerySet(models.QuerySet):
    def for_user(self, user):
        """Offers the user made, and offers on the user's products."""
        return self.filter(Q(buyer=user) | Q(product__owner=user))


class Offer(models.Model):
    STATUSES = [("open", "Open"), ("accepted", "Accepted"),
                ("paid", "Paid (practice)"), ("closed", "Closed")]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="offers")
    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="offers"
    )
    amount = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUSES, default="open")
    waiting_for_seller = models.BooleanField(default=True)  # False: the buyer must answer
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OfferQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Offer for {self.product}"

    def next_person(self):
        """The user who must answer now."""
        return self.product.owner if self.waiting_for_seller else self.buyer


class OfferStep(models.Model):
    """One line in the history of an offer."""

    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="steps")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=80)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.sender}: {self.text}"
