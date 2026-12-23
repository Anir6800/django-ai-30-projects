from django.conf import settings
from django.db import models

MAX_AMOUNT = 1_000_000  # the biggest amount we accept, in rupees
CATEGORIES = [
    ("food", "Food"),
    ("rent", "Rent"),
    ("travel", "Travel"),
    ("study", "Study"),
    ("bills", "Bills"),
    ("shopping", "Shopping"),
    ("fun", "Fun"),
    ("health", "Health"),
    ("other", "Other"),
]


class ExpenseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Users see only their own expenses. Guests see the samples."""
        if user.is_authenticated:
            return self.filter(owner=user)
        return self.filter(owner=None)


class Expense(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="expenses",
        help_text="Empty means a sample that everyone can see",
    )
    note = models.CharField("what did you buy?", max_length=100)
    category = models.CharField(max_length=10, choices=CATEGORIES, default="other")
    amount = models.DecimalField("amount in rupees", max_digits=10, decimal_places=2)
    date = models.DateField()

    objects = ExpenseQuerySet.as_manager()

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.note}: Rs. {self.amount}"


class Budget(models.Model):
    """The most money a user wants to spend on one category in a month."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets"
    )
    category = models.CharField(max_length=10, choices=CATEGORIES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["owner", "category"], name="one_budget_per_category")
        ]

    def __str__(self):
        return f"{self.get_category_display()}: Rs. {self.amount}"


class Report(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports"
    )
    month = models.DateField()  # always the first day of the month
    data = models.JSONField()
    tips = models.TextField()
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Report for {self.month:%B %Y}"
