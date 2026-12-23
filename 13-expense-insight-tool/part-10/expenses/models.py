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


class Expense(models.Model):
    note = models.CharField("what did you buy?", max_length=100)
    category = models.CharField(max_length=10, choices=CATEGORIES, default="other")
    amount = models.DecimalField("amount in rupees", max_digits=10, decimal_places=2)
    date = models.DateField()

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.note}: Rs. {self.amount}"
