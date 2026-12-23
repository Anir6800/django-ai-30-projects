T = "analyzer/templates/analyzer/"

def code(o):
    V = "analyzer/views.py"
    o.append("requirements.txt", "python-dotenv>=1.0\nrequests>=2.32\n")
    o.write(".env.example", '''
# Copy this file to .env and add your key. Never upload .env to GitHub.
# Leave the key empty to use demo mode.
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
''')
    o.replace("config/settings.py", "from pathlib import Path\n", "import os\nfrom pathlib import Path\n\nfrom dotenv import load_dotenv\n")
    o.replace("config/settings.py", "BASE_DIR = Path(__file__).resolve().parent.parent\n", "BASE_DIR = Path(__file__).resolve().parent.parent\nload_dotenv(BASE_DIR / '.env')\n")
    o.append("config/settings.py", '''
# AI settings. Without a key the app uses demo mode.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
''')
    o.write("analyzer/services/ai.py", '''
"""Learning advice from Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_advice(job_title, result):
    """Returns (advice text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(job_title, result)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_advice(job_title, result), "demo"


def build_prompt(job_title, result):
    # Only skill names are sent. The resume itself stays on our server.
    return (
        "You are a friendly career mentor for college students in India.\\n"
        f"Target job: {job_title}\\n"
        f"Skills the student has: {', '.join(result['matched']) or 'none'}\\n"
        f"Missing skills: {', '.join(result['missing']) or 'none'}\\n"
        "Write a 4-week learning plan in simple English, under 150 words. "
        "Use plain text without Markdown."
    )


def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False},
        timeout=30,
    )
    response.raise_for_status()
    return read_answer(response.json())


def read_answer(data):
    parts = [
        content.get("text", "")
        for step in data.get("steps", []) if step.get("type") == "model_output"
        for content in step.get("content", []) if content.get("type") == "text"
    ]
    text = "".join(parts).strip()
    if not text:
        raise ValueError("Gemini returned no text")
    return text


def demo_advice(job_title, result):
    missing = result["missing"]
    if not missing:
        return f"You already have the listed skills for {job_title}. Build one project to prove them."
    lines = [f"Your learning plan for {job_title}:"]
    for week, skill in enumerate(missing[:4], start=1):
        lines.append(f"Week {week}: Learn the basics of {skill} and make one small example.")
    if len(missing) > 4:
        lines.append("After that: " + ", ".join(missing[4:]) + ".")
    return "\\n".join(lines)
''')
    o.replace(V, "from .services.matcher import compare\n", "from .services.ai import get_advice\nfrom .services.matcher import compare\n")
    o.replace(V, '''        context["result"] = compare(resume.text, job.description, Skill.objects.all())
''', '''        result = compare(resume.text, job.description, Skill.objects.all())
        advice, source = get_advice(job.title, result)
        context["result"] = {**result, "advice": advice, "advice_source": source}
''')
    o.append(T + "_result.html", '''<div class="card card-body mt-3">
  <h3 class="h6">
    Learning plan
    <span class="badge text-bg-light border">
      {% if result.advice_source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span>
  </h3>
  {{ result.advice|linebreaks }}
</div>
''')

LESSON = dict(
    title="Connect the Gemini AI",
    goal="Ask Gemini for a learning plan, and use a demo answer when there is no key or internet.",
    outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Handle errors with a fallback"],
    analogy="Calling an API is like phoning an expert. You ask a clear question and wait for the reply. If nobody picks up, you use your own notes, which is our demo mode.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("analyzer/services/ai.py", "def get_advice", 9, "Try Gemini, then demo", ["No key means demo mode.", "Any network or answer problem also ends in demo mode.", "The page never crashes because of the AI."]),
          ("analyzer/services/ai.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."]),
          ("analyzer/services/ai.py", "def build_prompt", 14, "A clear and private prompt", ["We send skill names, not the resume.", "We ask for exactly four lines, so `check_plan` can test the answer."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/analyze/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/ai.py`.", "Show the advice in `_result.html`.", "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."],
    expected=["Without a key: a week-by-week plan with the label Demo answer", "With a key: a plan with the label Gemini answer", "The page works even when the internet is off"],
    mistakes=[("Demo answer is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
              ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
    task=["Create a .env file and read it in settings.", "Write a function that asks Gemini for a learning plan.", "Write a demo answer for when there is no key.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Change the prompt so the plan also suggests one mini project.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("What is a fallback?", "A second plan used when the first one fails."),
          ("Why do we send only skill names to the AI?", "To protect the private details in the resume.")])
