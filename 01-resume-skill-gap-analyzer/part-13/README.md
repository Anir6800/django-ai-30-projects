# Part 13: Main logic: find the skill gap

**Project:** AI Resume Skill-Gap Analyzer | **Day 13 of 21** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Compare the resume with the job using plain Python and show a match score.

After this part you can:

- Search text for whole words with regex
- Compare two lists using Python sets
- Calculate a percentage score

## The idea in simple words

You have a shopping list (the job) and a kitchen shelf (your resume). Tick what you already have. Whatever is not ticked is what you must buy, or here, learn.

- **Regular expression:** A pattern for searching text.
- **Set:** A group with no duplicates. `need - have` gives the missing items.
- **Alias:** Another name for the same skill: js means JavaScript.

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

Open http://127.0.0.1:8000/analyze/ in your browser.

## Build it yourself, step by step

1. Write `services/matcher.py`.
2. Create `AnalyzeForm`.
3. Write the `analyze` view and URL.
4. Create `analyze.html` and `_result.html`.
5. Test with the sample resume and Python Django Developer.

## Files in this part

| File | Status |
|---|---|
| `analyzer/forms.py` | changed |
| `analyzer/services/matcher.py` | new |
| `analyzer/static/analyzer/style.css` | changed |
| `analyzer/templates/analyzer/_result.html` | new |
| `analyzer/templates/analyzer/analyze.html` | new |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/urls.py` | changed |
| `analyzer/views.py` | changed |

## Code explained

### Find one skill

`analyzer/services/matcher.py`

```python
def has_skill(skill, text):
    names = [skill.name] + skill.aliases.split(",")
    for name in names:
        name = name.strip().lower()
        if not name:
            continue
        # The letter before and after must not be part of a longer word,
        # so "Java" is not found inside "JavaScript".
        pattern = r"(?<![a-z0-9+#])" + re.escape(name) + r"(?![a-z0-9+#])"
        if re.search(pattern, text.lower()):
            return True
    return False
```

- Aliases are checked too.
- The pattern stops Java from matching JavaScript.
- `re.escape` makes C++ safe to search.

### Compare with sets

`analyzer/services/matcher.py`

```python
def compare(resume_text, job_text, skills):
    skills = list(skills)
    have = find_skills(resume_text, skills)
    need = find_skills(job_text, skills)
    matched = need & have
    score = round(100 * len(matched) / len(need)) if need else 0
    return {
        "score": score,
        "matched": sorted(matched),
        "missing": sorted(need - have),
        "extra": sorted(have - need),
    }
```

- `&` means in both. `-` means only in the first.
- If the job has no known skill, the score is 0.

### Offer only allowed choices

`analyzer/forms.py`

```python
class AnalyzeForm(BootstrapMixin, forms.Form):
    resume = forms.ModelChoiceField(queryset=Resume.objects.none())
    job = forms.ModelChoiceField(queryset=JobDescription.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["resume"].queryset = user.resumes.all()
        self.fields["job"].queryset = JobDescription.objects.visible_to(user)
```

- The lists depend on the logged-in user.
- Nobody can choose another user's resume.

## Expected output

- The sample resume scores 60% for Python Django Developer
- A round meter shows the score
- The left list has your skills. The right list has Django, Docker, Linux and other missing skills

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Java is found inside JavaScript | Check the text before and after the word in the pattern. |
| `division by zero` | Handle a job that has no known skills. |
| The score is always 0 | Run `seed_demo` so the Skill table is not empty. |

## Quick quiz

1. What does need - have give?

   <details><summary>Answer</summary>Skills the job needs but the resume does not have.</details>

2. Why do we use re.escape?

   <details><summary>Answer</summary>Because + in C++ has a special meaning in regex.</details>

3. Job needs 10 skills and you have 7. What is the score?

   <details><summary>Answer</summary>70%</details>

---

Next: [Part 14](../part-14/README.md)
