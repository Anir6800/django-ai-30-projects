from django.contrib.auth.models import User
from exchange.models import Message, Profile, Skill
from exchange.services.ai import get_message
from exchange.services.matcher import score_person
from exchange.services.requests import change_status, send_request

user = User.objects.create_user("demo", password="demo-pass-123")
me = Profile.objects.create(user=user, name="Demo Student", about="I like computers and want to learn music.",
    free_times=["wd_evening", "we_morning"], is_open=True)
me.teaches.set(Skill.objects.filter(name__in=["Python Programming", "Excel"]))
me.learns.set(Skill.objects.filter(name__in=["Guitar", "Photography"]))
people = {p.name.split()[0]: p for p in Profile.objects.filter(user__username__startswith="sample_")}

first = send_request(me, people["Meera"], get_message(score_person(me, people["Meera"]))[0])
change_status(first, people["Meera"].user, "accept")
for author, text in [(people["Meera"], "Hi! Yes, I would like that. I am free on Saturday morning."),
                     (me, "Great. Shall we start with two easy chords and a small Python game?"),
                     (people["Meera"], "Perfect. See you at the library at 10.")]:
    Message.objects.create(exchange=first, author=author, text=text)
send_request(me, people["Joseph"], get_message(score_person(me, people["Joseph"]))[0])
# A sample student writes first, so visitors can try Accept.
send_request(people["Divya"], me, get_message(score_person(people["Divya"], me))[0])
