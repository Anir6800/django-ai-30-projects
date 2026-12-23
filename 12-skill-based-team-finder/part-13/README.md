# Part 13: Main logic: match people and skills

**Project:** Skill-Based Team Finder | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Give every student a match score and suggest a small team that covers the missing skills.

After this part you can:

- Compare lists with Python sets
- Combine three numbers into one score
- Build a team step by step with a greedy method

## The idea in simple words

You are packing for a trip with friends. You check what is missing from the bag, then ask the friend who has the most missing things first. You repeat until the bag is complete.

- **Jaccard similarity:** Shared items divided by all different items. 2 shared out of 4 gives 0.5.
- **Weight:** How important one part is. Skills count 60, interests 20 and free days 20.
- **Greedy method:** Always take the best next choice, and repeat.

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

Open http://127.0.0.1:8000/ideas/ in your browser.

## Build it yourself, step by step

1. Write `services/matcher.py`.
2. Add `missing_skills` to the idea model.
3. Write the `matches` view and URL.
4. Create `matches.html`.
5. Add a Find teammates button for the owner.
6. Test with your own idea and the sample students.

## Files in this part

| File | Status |
|---|---|
| `teams/models.py` | changed |
| `teams/services/__init__.py` | new |
| `teams/services/matcher.py` | new |
| `teams/static/teams/style.css` | changed |
| `teams/templates/teams/idea_detail.html` | changed |
| `teams/templates/teams/matches.html` | new |
| `teams/urls.py` | changed |
| `teams/views.py` | changed |

## Code explained

### Compare two lists

`teams/services/matcher.py`

```python
def jaccard(first, second):
    """Shared items divided by all different items: 0 is nothing shared, 1 is the same."""
    first, second = set(first), set(second)
    if not first | second:
        return 0
    return len(first & second) / len(first | second)
```

- `&` means in both. `|` means in at least one.
- Empty lists give 0, so we never divide by zero.

### Three parts, one score

`teams/services/matcher.py`

```python
skills = {skill.name for skill in person.skills.all()}
covers = skills & missing
score = (
    WEIGHTS["skills"] * (len(covers) / len(missing) if missing else 0)
    + WEIGHTS["interests"] * jaccard(person.interests, owner.interests)
    + WEIGHTS["days"] * jaccard(person.free_days, owner.free_days)
)
```

- Missing skills that this person covers count most.
- Interests and free days add up to 40 more points.

### Build the team

`teams/services/matcher.py`

```python
def suggest_team(matches, missing, size=3):
    """Picks again and again the person who covers most of what is still missing."""
    left, team = set(missing), []

    def gain(match):
        return len(left & set(match["covers"])), match["score"]

    while left and len(team) < size:
        best = max(matches, key=gain, default=None)
        if best is None or gain(best)[0] == 0:
            break
        team.append(best)
        left -= set(best["covers"])
    return team, sorted(left)
```

- Pick the person who covers most of what is left.
- Remove those skills and repeat, up to 3 people.

## Expected output

- Every match shows a score and its reasons
- The best match is at the top
- The box suggests a team that covers the missing skills

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| No matches are found | Run `seed_demo`, and choose skills that you do not have yourself. |
| `division by zero` | Handle an idea where no skill is missing. |
| The app asks for a profile first | This is correct. It needs your interests and free days. |

## Quick quiz

1. A = {web, ai} and B = {web, games}. What is the Jaccard value?

   <details><summary>Answer</summary>1 shared out of 3 different items, so about 0.33.</details>

2. Why do skills have the biggest weight?

   <details><summary>Answer</summary>The main purpose is to fill the missing skills.</details>

3. What does a greedy method do?

   <details><summary>Answer</summary>It takes the best next choice again and again.</details>

---

Next: [Part 14](../part-14/README.md)
