from pathlib import Path
from django.contrib.auth.models import User
from reviews.models import Review
from reviews.services.checker import run_check
from reviews.services.csv_reader import read_reviews

user = User.objects.create_user("demo", password="demo-pass-123")
with Path("samples/sample_reviews.csv").open("rb") as f:
    rows = read_reviews(f)
own = [Review.objects.create(owner=user, **row) for row in rows]
samples = list(Review.objects.filter(owner=None).order_by("pk"))
for review in [samples[0], samples[4], own[0], samples[7], own[4], own[2], own[6], samples[1]]:
    run_check(user, review)
