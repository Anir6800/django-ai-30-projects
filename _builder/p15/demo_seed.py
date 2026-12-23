from datetime import timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from journal.models import Entry
from journal.services.data import save_reflection

user = User.objects.create_user("demo", password="demo-pass-123")
today = timezone.localdate()
DAYS = [  # invented entries
    (0, 4, ["calm"], "Woke up early and had tea with friends. Slept well after a long week."),
    (2, 3, ["tired"], "Two practicals and a slow bus. Music helped on the way home."),
    (3, 2, ["worried", "tired"], "The exam timetable came. Kept reading the same page and slept late."),
    (5, 5, ["happy", "thankful"], "Cricket with friends and a long walk home. We laughed so much."),
    (7, 4, ["proud"], "Showed my project in class. My friends asked good questions."),
    (9, 2, ["lonely"], "Everyone went home for the weekend. Studied exam notes alone."),
    (11, 3, ["calm"], "Cleaned the room and listened to music. A quiet day."),
    (13, 4, ["thankful"], "My sister called. We talked about old school stories for an hour."),
    (16, 3, ["worried"], "Exam in one subject. It was okay, but I want to sleep earlier."),
    (19, 5, ["happy"], "College music evening. Sang one song with friends on stage."),
    (22, 2, ["sad", "tired"], "Argued with my brother. Could not sleep and stayed in my room."),
    (23, 4, ["calm", "thankful"], "Talked to my brother and made peace. Long walk by the lake."),
    (27, 3, [], "Normal day. Classes, lunch, library, sleep."),
]
for ago, mood, feelings, text in DAYS:
    entry = Entry.objects.create(owner=user, date=today - timedelta(days=ago), mood=mood, feelings=feelings, text=text)
    if ago in (0, 3): save_reflection(entry, allow_ai=False)
