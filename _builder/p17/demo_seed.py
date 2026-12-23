from datetime import timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from fitness.models import Profile
from fitness.services.plans import mark_done, save_plan

user = User.objects.create_user("demo", password="demo-pass-123")
Profile.objects.create(user=user, goal="general", level=2, days=3, minutes=20, equipment=["mat"], limits=["wrist"])
today = timezone.localdate()
# (days ago, days done, effort): invented workouts, always relative to today
for ago, done in [(24, [(0, 3), (2, 2)]), (17, [(0, 2)]), (10, [(0, 2), (2, 1), (4, 2)]), (2, [(0, 2), (2, 2)])]:
    plan = save_plan(user)
    plan.start = today - timedelta(days=ago); plan.save()
    for number, effort in done:
        log = mark_done(plan, number, effort)
        log.date = plan.start + timedelta(days=number); log.save()
