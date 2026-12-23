"""Reuses Project 1's general lessons (parts 1, 2, 3, 4, 10, 20) in other projects.

    from reuse import reuse
    code, LESSON = reuse(1, TEXT)

TEXT maps Project 1 phrases to this project's phrases (see AUTHORING.md for the required keys).
All replacements happen in one pass, longest phrase first, so they cannot affect each other.
"""
import importlib.util, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REUSABLE = {1, 2, 3, 4, 10, 20}
# Words that only make sense in Project 1. Finding one afterwards means a phrase is missing from TEXT.
LEFTOVER = re.compile(r"analyz|skill|resume|\bjobs?\b|job_|JobForm|JobDesc", re.I)
KEYS = {  # key in TEXT -> phrase in Project 1
    "name": "AI Resume Skill-Gap Analyzer", "brand": "Skill-Gap Analyzer", "app": "analyzer",
    "headline": "Find the skills missing from your resume",
    "subline": "Compare your resume with any job description and know what to learn next.",
    "subline_short": "Compare your resume with any job description.",
    "about_short": "Find your missing skills.",
    "about_long": "This app reads a resume and a job description, finds the skills in both,\n   and shows which skills you still need to learn.",
    "step1": "Upload your resume", "step1_text": "PDF or text file.",
    "step2": "Choose a job", "step2_text": "Use a sample or add your own.",
    "step3_long": "See your missing skills", "step3": "See the gap", "step3_text": "Get a score and missing skills.",
    "entity": "job", "form": "JobForm", "jobs_word": "jobs",
    "color": "#0f766e", "color_dark": "#134e4a", "color_soft": "#f0fdfa", "color_border": "#99f6e4",
    "tests": "16 tests", "demo_steps": "sign up, upload the sample resume, analyze, open the dashboard, open the API",
    "private_note": "Resumes are personal data. Use made-up resumes for a college demo.",
    "uploads_note": "SQLite data and uploaded resumes",
}


class Sub:
    def __init__(self, ops, fix):
        self.ops, self.fix, self.root = ops, fix, ops.root

    def write(self, p, t): self.ops.write(self.fix(p), self.fix(t))
    def replace(self, p, a, b): self.ops.replace(self.fix(p), self.fix(a), self.fix(b))
    def append(self, p, t): self.ops.append(self.fix(p), self.fix(t))
    def run(self, *a): return self.ops.run(*[self.fix(x) for x in a])


def deep(value, fn):
    if isinstance(value, str): return fn(value)
    if isinstance(value, dict): return {k: deep(v, fn) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return type(value)(deep(v, fn) for v in value)
    return value


def reuse(n, text, allow=()):
    """allow: words of LEFTOVER that are correct in this project, for example ("resume",)."""
    assert n in REUSABLE, f"part {n} cannot be reused"
    missing = set(KEYS) - set(text)
    assert not missing, f"TEXT needs: {sorted(missing)}"
    e = text["entity"]
    pairs = {old: text[k] for k, old in KEYS.items() if k not in ("entity", "jobs_word")}
    pairs |= {f"job_{v}": f"{e}_{v}" for v in ("list", "detail", "create", "update", "delete")}
    pairs |= {"/jobs/add/": text.get("add_url", f"/{e}s/add/"), "job_": f"{e}_", "edit or delete jobs": f"edit or delete {text['jobs_word']}"}
    pairs |= text.get("more", {})
    rx = re.compile("|".join(re.escape(k) for k in sorted(pairs, key=len, reverse=True)))

    def fix(s):
        out = rx.sub(lambda m: pairs[m[0]], s)
        checked = out
        for good in sorted(set(pairs.values()), key=len, reverse=True):
            if good: checked = checked.replace(good, "")
        hit = LEFTOVER.search(checked)
        if hit and hit[0].lower() not in {a.lower() for a in allow}:
            raise AssertionError(f"part {n}: Project 1 word {hit[0]!r} left in: ...{checked[max(0, hit.start()-60):hit.end()+60]!r}")
        return out

    f = HERE / f"p01/part{n:02d}.py"
    spec = importlib.util.spec_from_file_location(f"reuse{n}", f); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return (lambda o: mod.code(Sub(o, fix))), deep(mod.LESSON, fix)
