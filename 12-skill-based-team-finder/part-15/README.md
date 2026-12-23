# Part 15: Send invites and build the team

**Project:** Skill-Based Team Finder | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every invite, let the other student accept or decline, and show the final team.

After this part you can:

- Save a status with choices
- Allow only the right person to answer
- Show contact details only after both agree

## The idea in simple words

An invite is like a wedding card with a reply slip. One person sends it, only the guest can fill in the reply, and the host keeps a list of all answers.

- **Status:** A small word that shows the present step: waiting, accepted or declined.
- **Service function:** One function that does the full job, used by pages and later by the API.
- **Unique constraint:** A database rule. Here: one invite for each student and idea.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/invites/ in your browser.

## Build it yourself, step by step

1. Create the `Invite` model and migrate.
2. Write `services/invites.py`.
3. Add a send button to the invite page.
4. Write the list, answer and delete views.
5. Show the team on the idea page.
6. Test with two accounts in two browsers.

## Files in this part

| File | Status |
|---|---|
| `teams/admin.py` | changed |
| `teams/forms.py` | changed |
| `teams/migrations/0004_invite.py` | new |
| `teams/models.py` | changed |
| `teams/services/invites.py` | new |
| `teams/templates/teams/_status.html` | new |
| `teams/templates/teams/base.html` | changed |
| `teams/templates/teams/idea_detail.html` | changed |
| `teams/templates/teams/idea_list.html` | changed |
| `teams/templates/teams/invite.html` | changed |
| `teams/templates/teams/invite_list.html` | new |
| `teams/templates/teams/matches.html` | changed |
| `teams/urls.py` | changed |
| `teams/views.py` | changed |

## Code explained

### Check, then save

`teams/services/invites.py`

```python
def send_invite(idea, person, message):
    owner = Profile.objects.filter(user=idea.owner).first()
    if owner is None:
        raise InviteError("Please make your profile first.")
    if not person.is_open or person == owner:
        raise InviteError("This student cannot be invited.")
    if Invite.objects.filter(idea=idea, person=person).exists():
        raise InviteError("You have already invited this student.")
    match = score_person(person, owner, idea.missing_skills())
    return Invite.objects.create(
        idea=idea, person=person, message=message,
        score=match["score"], covers=match["covers"],
    )
```

- Every rule is checked before saving.
- `InviteError` carries a message for the user.

### Only the invited student can answer

`teams/views.py`

```python
def invite_answer(request, pk):
    invite = get_object_or_404(Invite, pk=pk, person__user=request.user)
    if request.method == "POST":
        answer_invite(invite, accept=request.POST.get("answer") == "accept")
        messages.success(request, f"Invite {invite.get_status_display().lower()}.")
    return redirect("invite_list")
```

- The search includes `person__user=request.user`.
- The answer is saved only on POST.

### The team grows

`teams/models.py`

```python
def missing_skills(self):
    """Needed skills that nobody in the team has yet."""
    needed = {skill.name for skill in self.skills.all()}
    team = Profile.objects.filter(Q(user=self.owner) | Q(pk__in=self.members()))
    return needed - set(team.values_list("skills__name", flat=True))

def members(self):
    """Profiles that accepted an invite."""
    return Profile.objects.filter(invites__idea=self, invites__status="accepted")
```

- Members who accepted are counted now.
- Their skills are no longer missing.

## Expected output

- A sent invite appears in both accounts
- After Accept, both students see the contact details
- The new teammate's skills are no longer missing

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Sample students never answer | They are only sample data. Make a second account to test the answers. |
| `UNIQUE constraint failed` | Check for an old invite before you create a new one. |
| Everyone can see the phone number | Print the contact only when the status is accepted. |

## Quick quiz

1. Who is allowed to answer an invite?

   <details><summary>Answer</summary>Only the student who received it.</details>

2. Why is the contact hidden at first?

   <details><summary>Answer</summary>Both students must agree before private details are shared.</details>

3. What does the unique constraint stop?

   <details><summary>Answer</summary>Two invites for the same student and idea.</details>

---

Next: [Part 16](../part-16/README.md)
