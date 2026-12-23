"""Finds skills in text and compares a resume with a job. No AI needed."""
import re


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


def find_skills(text, skills):
    return {skill.name for skill in skills if has_skill(skill, text)}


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
