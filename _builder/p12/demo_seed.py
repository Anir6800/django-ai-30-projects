from django.contrib.auth.models import User
from teams.models import Profile, ProjectIdea, Skill
from teams.services.ai import get_message
from teams.services.invites import answer_invite, send_invite
from teams.services.matcher import score_person

def skills(*names): return Skill.objects.filter(name__in=names)
def invite(idea, person, accept=None):
    match = score_person(person, idea.owner.profile, idea.missing_skills())
    result = send_invite(idea, person, get_message(idea, match)[0])
    if accept is not None: answer_invite(result, accept)

user = User.objects.create_user("demo", password="demo-pass-123")
me = Profile.objects.create(user=user, name="Demo Student", course="Second year, IT", about="I like small, useful web projects.",
    interests=["web", "education"], free_days=["wed", "sat", "sun"], contact="demo@example.com", is_open=True)
me.skills.set(skills("Python", "Writing", "Git"))
idea = ProjectIdea.objects.create(owner=user, title="Lost and Found Board", topic="web",
    summary="A college website where students post lost and found things with a photo and the place.")
idea.skills.set(skills("Python", "Django", "SQL", "UI Design", "React", "Testing"))
second = ProjectIdea.objects.create(owner=user, title="Class Timetable Bot", topic="ai",
    summary="A small chat helper that answers questions about rooms, teachers and class times.")
second.skills.set(skills("Python", "Machine Learning", "Android", "Planning"))
people = {p.name.split()[0]: p for p in Profile.objects.filter(user__username__startswith="sample_")}
invite(idea, people["Arjun"], True)
invite(idea, people["Meera"])
invite(second, people["Karan"], False)
invite(second, people["Divya"])
# One sample student invites the demo user, so visitors can try Accept.
theirs = ProjectIdea.objects.create(owner=people["Fatima"].user, title="Health Camp Helper", topic="health",
    summary="A simple website that shows free health camps in the city and reminds people of the date.")
theirs.skills.set(skills("Python", "HTML and CSS", "Writing", "Planning"))
invite(theirs, me)
