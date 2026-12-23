from django.contrib.auth.models import User
from mailhelper.models import ReceivedEmail
from mailhelper.services.reply_writer import run_reply

user = User.objects.create_user("demo", password="demo-pass-123", first_name="Asha")
EMAILS = [
    ("Ms. Joshi", "Project review meeting", "Can we meet on Thursday at 11 am to review your project? Please confirm the time.", "I can come on Thursday at 11 am\nI will bring my laptop and the report", "formal", "normal"),
    ("Rohan", "Python exam", "Which chapters are important for the Python exam? How should I prepare?", "Chapters 1 to 6 are important", "friendly", "short"),
    ("Mr. Nair", "Broken tap in room 12", "The tap in room 12 is broken since Monday. I am unhappy because nobody came to repair it.", "The plumber will come on Tuesday morning\nYou can use the tap near room 10 until then", "sorry", "normal"),
    ("Meera", "Your notes", "Thank you so much for the notes. They helped me a lot.", "I will share the next chapter on Friday", "friendly", "normal"),
    ("Kabir", "Leave on Monday", "I have fever and cannot come to the lab on Monday. Please allow one day of leave.", "Your leave for Monday is fine", "formal", "short"),
    ("Mr. Rao", "Lab invitation for juniors", "Please join us on Saturday to show your project to the first year students.", "I would love to show my project on Saturday", "formal", "normal"),
]
for name, subject, body, points, tone, length in EMAILS:
    email = ReceivedEmail.objects.create(owner=user, sender_name=name, subject=subject, body=body, key_points=points, tone=tone, length=length)
    if name != "Kabir": run_reply(user, email)
