"""Writes the main README and one README per finished project."""
import json
import subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parent
NAMES = ["AI Resume Skill-Gap Analyzer", "Smart Lost-and-Found Matcher", "AI Mock Interview Room", "Voice Lecture-to-Notes Converter", "AI Food Recipe Finder", "Plant Disease Identifier", "Fake Product Review Detector", "AI Travel Day Planner", "Code Explanation and Debug Tool", "AI Book Recommendation Platform", "Image Caption and Hashtag Maker", "Skill-Based Team Finder", "Personal Expense Insight Tool", "AI Grammar and Tone Rewriter", "Mental Wellness Journal", "Weather-Based Outfit Recommender", "AI Fitness Workout Generator", "Movie Mood Recommendation App", "Smart Document Summarizer", "AI Email Reply Generator", "Blood Donor Finder", "Second-Hand Product Marketplace", "Local Service Finder", "Pet Care Assistant", "Digital Recipe Notebook", "Online Skill Exchange", "AI Language Pronunciation Assistant", "Smart Parking Slot Finder", "Image-Based Plant Identifier", "AI News Summary and Bias Detector"]
TRACKED = set(subprocess.run(['git', 'ls-files', '--', '*/final-presentation.pptx'], cwd=REPO, capture_output=True, text=True).stdout.replace('/final-presentation.pptx', '').split())
MAIN = json.loads((HERE / 'demo_links.json').read_text())['main']
rows, sites, new = [], [], 0
for i, name in enumerate(NAMES, 1):
    m = HERE / f"p{i:02d}/meta.json"
    complete = m.exists() and json.loads(m.read_text())['folder'] in TRACKED
    if not complete:
        rows.append(f"| {i} | {name} | Coming soon | |"); continue
    meta = json.loads(m.read_text())
    new += meta['parts'] == 21
    meta['demo'] = f"{MAIN}/{meta['folder']}/"
    sites.append({'number': i, 'folder': meta['folder'], 'name': name, 'tagline': meta['tagline'] + '.'})
    rows.append(f"| {i} | [{name}]({meta['folder']}/README.md) | Ready | {('[Open demo](' + meta['demo'] + ')') if meta.get('demo') else ''} |")
    o = [f"# {name}", "", meta["tagline"] + ".", "", f"![Finished project]({'part-%02d' % meta['parts']}/screenshot.png)", "",
         *([f"**Live demo:** {meta['demo']} (login: `demo` / `demo-pass-123`)", ""] if meta.get("demo") else []),
         f"## {meta['parts']}-day plan", "", "Every folder is a complete project that runs on its own.", "", "| Day | Lesson | Slides | Task |", "|---|---|---|---|"]
    for n in range(1, meta["parts"] + 1):
        title = (REPO / meta["folder"] / f"part-{n:02d}/README.md").read_text().splitlines()[0].split(": ", 1)[1]
        o.append(f"| {n} | [{title}](part-{n:02d}/README.md) | [PPT](part-{n:02d}/lesson-{n:02d}.pptx) | [Task](part-{n:02d}/TASK.txt) |")
    o += ["", "For the last day: [final-presentation.pptx](final-presentation.pptx). Students add their own name and college.", ""]
    (REPO / meta["folder"] / "README.md").write_text("\n".join(o))
(REPO / "demos/sites.json").write_text(json.dumps(sites, indent=1) + "\n")
INTRO = "Each project is taught in " + ("21" if new == 30 else "20 or 21") + " parts, one for each working day, from setup to going online. Part 21 adds an AI chat."
(REPO / "README.md").write_text("\n".join(["# 30 Django AI Projects for a One-Month Internship", "",
 INTRO, "",
 "| No. | Project | Status | Live demo |", "|---|---|---|---|", *rows, "", "## How to use", "",
 "1. Teach with the day's `lesson-XX.pptx`. Teaching notes and quiz answers are in the speaker notes.",
 "2. Give students the day's `TASK.txt`. It has no solution.", "3. Compare their work with the code in that day's folder.",
 "4. `README.md` in each part explains the code in simple English.", "",
 f"**All live demos are on one website: {MAIN}** They share one public login (`demo` / `demo-pass-123`) and reset often. Never enter real personal details.", "",
 "**AI:** projects with 21 parts have an AI chat and a page called How we use AI. Add a free Gemini key as `GEMINI_API_KEY` in `.env` to switch it on.", "",
 "**Needs:** Python 3.10 or newer. Without a key, AI features show demo answers and the chat asks for a key.", "",
 "The `_builder` folder is only for the author. It creates the part folders and slides. Students can ignore it.", ""]))
