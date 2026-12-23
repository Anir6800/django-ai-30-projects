from django.contrib.auth.models import User
from writer.models import Draft
from writer.services.rewriter import run_rewrite

user = User.objects.create_user("demo", password="demo-pass-123")
own = Draft.objects.create(owner=user, title="Project submission email", tone="formal",
    text="hey sir, i have finished my django project. the the report is ready ,but i can't upload it. pls tell me what to do on monday")
for draft in list(Draft.objects.filter(owner=None).order_by("pk")) + [own]:
    run_rewrite(user, draft)
