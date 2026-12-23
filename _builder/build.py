"""Builds one project's part folders from its lesson files.

Usage: python build.py p01
Each pNN/partMM.py holds the code changes for that day plus the lesson text.
Every part folder is the previous part's code with that day's changes applied.
"""
import importlib.util, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SKIP = shutil.ignore_patterns("__pycache__", "db.sqlite3", "media", "staticfiles", ".env")

PROBLEMS = []


class Ops:
    """File operations a lesson can use. All of them fail loudly."""
    def __init__(self, root):
        self.root, self.changed = root, {}

    def write(self, path, text):
        f = self.root / path
        self.changed.setdefault(path, "changed" if f.exists() else "new")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text.lstrip("\n"), encoding="utf-8")

    def replace(self, path, old, new):
        f = self.root / path
        text = f.read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{path}: found {text.count(old)}x: {old[:70]!r}"
        f.write_text(text.replace(old, new), encoding="utf-8")
        self.changed.setdefault(path, "changed")

    def append(self, path, text):
        f = self.root / path
        f.write_text(f.read_text(encoding="utf-8").rstrip("\n") + "\n" + text, encoding="utf-8")
        self.changed.setdefault(path, "changed")

    def run(self, *args):
        before = {p: p.stat().st_mtime_ns for p in self.root.rglob("*") if p.is_file()}
        # Hide "black" so generated files look the same as on a student's computer.
        dirs = [d for d in os.environ["PATH"].split(os.pathsep) if not (Path(d) / "black").exists()]
        env = {**os.environ, "PATH": os.pathsep.join(dirs)}
        r = subprocess.run([sys.executable, *args], cwd=self.root, capture_output=True, text=True, env=env)
        assert r.returncode == 0, r.stdout + r.stderr
        for p in sorted(self.root.rglob("*")):
            rel = p.relative_to(self.root).as_posix()
            if p.is_file() and p not in before and "__pycache__" not in rel and "sqlite" not in rel:
                self.changed.setdefault(rel, "new")
        return r.stdout


def snippet(root, path, start, count):
    lines = (root / path).read_text(encoding="utf-8").splitlines()
    hits = [i for i, l in enumerate(lines) if start in l]
    assert hits, f"{path}: snippet start not found: {start!r}"
    out = lines[hits[0]:hits[0] + count]
    while out and not out[-1].strip():
        out.pop()
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    out = [l[pad:] for l in out]
    if len(out) > 17:
        PROBLEMS.append(f"{path}: snippet too tall")
    PROBLEMS.extend(f"{path}: too wide for a slide ({len(l)}): {l}" for l in out if len(l) > 90)
    return "\n".join(out)


def check_home(root):
    """A list missing from the view gives an empty home page without any error, so we look for it."""
    views = "\n".join(p.read_text(encoding="utf-8") for p in root.rglob("*.py"))
    for page in root.rglob("home.html"):
        for name in re.findall(r"{% for [\w, ]+ in (\w+) ", page.read_text(encoding="utf-8")):
            assert f'"{name}":' in views or f"{name}=" in views, f"home.html needs {name!r}, but no view sends it"


def readme(meta, n, L, changed):
    total = meta["parts"]
    o = [f"# Part {n:02d}: {L['title']}", "",
         f"**Project:** {meta['name']} | **Day {n} of {total}** | Slides: `lesson-{n:02d}.pptx` | Task: `TASK.txt`", "",
         "## Goal", "", L["goal"], "", "After this part you can:", ""]
    o += [f"- {x}" for x in L["outcomes"]]
    o += ["", "## The idea in simple words", "", L["analogy"], ""]
    o += [f"- **{a}:** {b}" for a, b in L["concepts"]]
    o += ["", "## Run this part", "",
          "This folder is a complete project. Open a terminal **inside this folder** and run:", "",
          "```bash", "python -m venv venv", "```", "",
          "Activate it on Windows:", "", "```bash", "venv\\Scripts\\activate", "```", "",
          "Or on Mac/Linux:", "", "```bash", "source venv/bin/activate", "```", "", "Then:", "",
          "```bash", *L["run"], "```", "", f"Open {L.get('open', 'http://127.0.0.1:8000/')} in your browser.", ""]
    if L.get("build"):
        o += ["## Build it yourself, step by step", ""] + [f"{i}. {s}" for i, s in enumerate(L["build"], 1)] + [""]
    o += ["## Files in this part", "", "| File | Status |", "|---|---|"]
    o += [f"| `{p}` | {s} |" for p, s in sorted(changed.items())]
    o += ["", "## Code explained", ""]
    for c in L["snips"]:
        ext = {"py": "python", "html": "html", "css": "css"}.get(c["file"].rsplit(".", 1)[-1], "text")
        o += [f"### {c['title']}", "", f"`{c['file']}`", "", f"```{ext}", c["code"], "```", ""]
        o += [f"- {x}" for x in c["notes"]] + [""]
    o += ["## Expected output", ""] + [f"- {x}" for x in L["expected"]]
    o += ["", f"![Part {n} output](screenshot.png)", "", "## Common mistakes", "", "| Problem | Fix |", "|---|---|"]
    o += [f"| {a} | {b} |" for a, b in L["mistakes"]]
    o += ["", "## Quick quiz", ""]
    for i, (q, a) in enumerate(L["quiz"], 1):
        o += [f"{i}. {q}", "", f"   <details><summary>Answer</summary>{a}</details>", ""]
    nxt = f"Next: [Part {n+1:02d}](../part-{n+1:02d}/README.md)" if n < total else "This is the finished project. Well done!"
    return "\n".join(o + ["---", "", nxt, ""])


def task(meta, n, L):
    line = "=" * 60
    o = [line, f"{meta['name'].upper()}", f"DAY {n} OF {meta['parts']}: {L['title'].upper()}", line, "",
         "GOAL", L["goal"], "", "YOUR TASK"]
    o += [f"{i}. {t}" for i, t in enumerate(L["task"], 1)]
    o += ["", "YOU ARE DONE WHEN"] + [f"[ ] {t}" for t in L["done"]]
    o += ["", "EXTRA CHALLENGE (OPTIONAL)", L["extra"], "", "SUBMIT",
          "- A screenshot of the working page or terminal",
          f'- Your code, committed with the message "Day {n}: {L["title"]}"', ""]
    return "\n".join(o)


def main(pid):
    src = HERE / pid
    sys.path[:0] = [str(HERE), str(src)]
    meta = json.loads((src / "meta.json").read_text())
    out = REPO / meta["folder"]
    work = Path(os.environ.get("WORK", "/tmp/django30")) / pid
    shutil.rmtree(work, ignore_errors=True)
    state = work / "state"
    state.mkdir(parents=True)
    decks = []
    design = importlib.import_module("design") if (src / "design.py").exists() else None  # the project's own look
    for n in range(1, meta["parts"] + 1):
        f = src / f"part{n:02d}.py"
        if not f.exists():
            print("stopping before missing", f.name); break
        spec = importlib.util.spec_from_file_location(f.stem, f)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        ops = Ops(state)
        mod.code(ops)
        if design:
            design.apply(n, ops)
        check_home(state)
        subprocess.run([sys.executable, "manage.py", "check"], cwd=state, check=True, capture_output=True)
        r = subprocess.run([sys.executable, "manage.py", "makemigrations", "--check", "--dry-run"],
                           cwd=state, capture_output=True, text=True)
        assert r.returncode == 0, f"part {n}: missing migration\n{r.stdout}{r.stderr}"
        L = dict(mod.LESSON)
        if design:
            L.update(design.LESSONS.get(n, {}))
        L["snips"] = [dict(file=p, title=t, notes=notes, code=snippet(state, p, s, c))
                      for p, s, c, t, notes in L["code"]]
        dest = out / f"part-{n:02d}"
        keep = {k.name: k.read_bytes() for k in dest.glob("*") if k.suffix in (".png", ".pptx")} if dest.exists() else {}
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(state, dest, ignore=SKIP)
        for k, v in keep.items():
            (dest / k).write_bytes(v)
        (dest / "README.md").write_text(readme(meta, n, L, ops.changed), encoding="utf-8")
        (dest / "TASK.txt").write_text(task(meta, n, L), encoding="utf-8")
        L.update(n=n, shot=str(dest / "screenshot.png"), out=str(dest / f"lesson-{n:02d}.pptx"))
        decks.append(L)
        print(f"part {n:02d} ok  {L['title']}  ({len(ops.changed)} files)")
    assert not PROBLEMS, "\n".join(PROBLEMS)
    (work / "decks.json").write_text(json.dumps(dict(meta=meta, out=str(out), lessons=decks), indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
