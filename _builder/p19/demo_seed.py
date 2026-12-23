from django.contrib.auth.models import User
from docs.models import Document
from docs.services.history import create_summary

user = User.objects.create_user("demo", password="demo-pass-123")
for title, length in [("Library rules for students", "short"), ("How solar panels make electricity", "long"),
                      ("Why every computer needs a backup", "medium"), ("One month without plastic in the canteen", "short"),
                      ("Water use in our college hostel", "medium")]:
    create_summary(user, Document.objects.get(title=title), length, use_ai=False)
