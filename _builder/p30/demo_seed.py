from django.contrib.auth.models import User
from news.models import Article
from news.services.reports import create_report

user = User.objects.create_user("demo", password="demo-pass-123")
for pk in Article.objects.order_by("id").values_list("pk", flat=True):
    create_report(user, Article.objects.get(pk=pk), use_ai=False)
