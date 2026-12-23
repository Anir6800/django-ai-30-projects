# How to write a project (for authors)

Project 1 (`p01/`) is the approved standard. Read all of `p01/` first and match its difficulty, lesson voice and quality.
Audience: beginners in India who know only basic Python. Simple English, short sentences, no slang. Every lesson has the same LESSON keys as p01.

## Files for project NN
- `pNN/meta.json`: name (exact PDF name), folder (`NN-short-name`), parts (20), tagline, app, seed_line (exact text printed by seed_demo after "Ready: "), shell_code (`Model.objects.create(...)` that works on an empty database for Part 5's screenshot), vercel (`django-ai-NN-short-name`, at most 40 characters).
- `pNN/part01.py` to `part20.py`: each has `code(o)` and `LESSON`.
- `pNN/shots.js`: drives a real browser through each part and saves the screenshot. Copy p01's helper structure and its strict checks.
- `pNN/final.json`: content of the final presentation (14 slides like p01, with `result.png` and `dashboard.png` saved by shots.js in part 20).
- `pNN/demo_seed.py`: creates user `demo` / `demo-pass-123` with good sample data.

## Reused lessons
Parts 1, 2, 3, 4, 10 and 20 are almost the same in every project. Do not rewrite them:

    from text import TEXT
    from reuse import reuse
    code, LESSON = reuse(1, TEXT)

Put `TEXT` in `pNN/text.py`. Required keys are in `reuse.KEYS`; `more` (dict) maps any other Project 1 phrase; `allow` lists real words of your project.
Requirements for reuse: the main model has function views named `<entity>_list`, `_detail`, `_create`, `_update`, `_delete`, and URLs with the same names; the login redirect is `<entity>_list`; the detail template has Edit and Delete links exactly like p01 part 9.
You can wrap a reused part: call the reused `code(o)`, then do more `o.` operations, and edit the LESSON dict. Check the text reads naturally in your project. In part 2-4, the analogy and quiz may stay the same.
Write parts 5-9 and 11-19 yourself. p01's code is a base to adapt (admin, list/detail, forms, owner rules, uploads, search, charts, API, tests).

## 20-part plan
5 models, 6 admin + seed_demo, 7 list/detail, 8 add form, 9 edit/delete/validation, 10 accounts, 11 owner and permissions, 12 the project's special input (upload, location, audio...), 13 main logic in plain Python (`services/`), 14 AI or outside API with demo mode, 15 saved results/history, 16 search, filters, pagination, 17 dashboard with charts, 18 REST API, 19 tests + 404/500 pages, 20 deployment.
Adapt 12-17 to the project, but every project needs all of: an algorithm students can explain, a results page, a dashboard, an API and tests.

## Rules
- **Everything works without any key or internet.** Demo mode is real, simple logic or clearly labelled sample output. Never show made-up output as if AI or live data produced it. The page always shows the source ("Demo mode" or "Written by Gemini AI").
- Gemini calls: only the Interactions API, exactly as in p01 `services/ai.py`: POST `https://generativelanguage.googleapis.com/v1beta/interactions`, header `x-goog-api-key`, body `model`, `input`, `store: False`; answer in `steps[type=model_output].content[type=text].text`. Model setting stays `gemini-3.5-flash-lite` (accepts text, image, audio).
  - Image or audio: `"input": [{"type": "text", "text": prompt}, {"type": "image", "data": <base64>, "mime_type": "image/jpeg"}]` (or `"type": "audio"`, `"mime_type": "audio/mp3"` / `"audio/wav"`). Whole request at most 20 MB.
  - JSON answer: add `"response_format": {"type": "text", "mime_type": "application/json", "schema": {...}}`, then `json.loads` and check the result. Any problem falls back to demo mode.
  - Never use another SDK, endpoint or model. Never log prompts or keys. Catch `requests.RequestException` and `ValueError`.
- No key-only services. Weather: Open-Meteo (no key). Maps: Leaflet 1.9.4 from cdn.jsdelivr.net/npm with OpenStreetMap tiles and attribution; distance by haversine in Python. TMDB and news APIs: optional key, with built-in sample data. Payment: a clearly labelled pretend payment, never a card form.
- Requirements stay small: Pillow for images, scikit-learn only where the plan says so. No Celery/Redis (beginners on Windows cannot run them); mention it in "extra" where it fits.
- Security: owner checks on every page and API, POST for changes, file type and size checks (open images with Pillow and verify), no user text inside JavaScript, `json_script` for data, private uploads are served through an owner-checked view, never by exposing MEDIA.
- Health, wellness, blood and fitness projects: show short, clear safety notes. No diagnosis. Wellness journal: show help contacts (Tele-MANAS 14416 and 112 in India) and never let AI handle crisis text; send no journal text to AI unless the user clicks to allow it.
- Sample people and data are invented and marked as samples. Use safe fake phone numbers such as 90000 00001. No real brands' reviews, no real news articles: write original samples.
- Sample images: draw them with Pillow inside `code(o)`; no downloads. Tests and check scripts never call the internet; browser checks must pass offline from outside APIs (the CDN works).
- Code shown on slides: at most 17 lines and 90 characters a line. `build.py` reports violations. Prefer 6-13 lines.
- LESSON facts must be true: check every number (test count, scores, seed counts) against what the app really prints.
- 12 to 18 tests in part 19, including privacy, bad uploads/inputs, AI success (mock), AI failure fallback, API permission.
- Pick a site colour that suits the project (white text on it must be readable) through TEXT.

## Commands
    . <env file you were given>
    ./make.sh pNN build     # part folders, README, TASK
    ./make.sh pNN check     # all 20 parts in a real browser (about 1 minute)
    ./make.sh pNN decks     # slides, with validation
    ./make.sh pNN demo      # demos/<folder>
    ./make.sh pNN all
Do not edit shared files (`build.py`, `deck.js`, `reuse.py`, `check_part.sh`, `make.sh`, `demo.py`, `index.py`, `p01/`). Report a problem instead. Do not run git commands.
