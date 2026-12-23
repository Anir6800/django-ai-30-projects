from aikit import part21

code, LESSON = part21(
    app="analyzer", brand="Skill-Gap Analyzer", title="Career helper",
    does='''The app compares a resume with a job description, shows a match score and lists the missing skills.
Pages: Jobs (sample jobs and the user's own jobs), Resumes (upload PDF or TXT, up to 2 MB), Analyze (choose a resume and a job), History (old results), Dashboard (charts).
The score is the share of the job's known skills that are also on the resume. The app cannot read scanned photos.
Topic: resumes, job skills, learning plans, interviews and first jobs for students in India.''',
    models="", share="job titles, scores and skill names",
    facts='''
def my_facts(user):
    """The last results of this user: only job titles, scores and skill names. Never the resume."""
    lines = []
    for result in user.analyses.select_related("job")[:5]:
        missing = ", ".join(result.missing) or "nothing"
        lines.append(f"{result.job.title}: score {result.score}%, missing skills: {missing}")
    return "\\n".join(lines) or "No results yet."

''',
    ideas=["How is my score calculated?", "How can I learn Django in one month?", "How do I write a good resume?"],
    features=[dict(name="Learning plan", sends="the job title and the names of the skills you have and miss",
                   never="the resume, your name or your contact details",
                   checks="the plan must have exactly four weeks, or the app shows its own demo plan")])
