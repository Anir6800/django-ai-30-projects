from common import AI_HEAD, ASK_TEXT, KEY_STEPS, M14, PRIVACY_STEP, RUN, env
from text import K


def code(o):
    o = K.ops(o)
    V = "books/views.py"
    env(o)
    o.write("books/services/ai.py", '''
"""A friendly note about the best suggestion, from Gemini or from our own reasons."""
import logging

''' + AI_HEAD + '''

def get_note(items, liked_titles):
    """Returns (note, source). Source is "gemini" or "demo"."""
    if not items:
        return "", "demo"
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(items[0], liked_titles)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_note(items[0]), "demo"


def build_prompt(item, liked_titles):
    # We send book titles and moods only. The user's name stays on our server.
    return (
        "You are a friendly librarian for college students in India.\\n"
        f"Suggested book: {item['title']} by {item['author']} ({item['genre']})\\n"
        f"Why our program chose it: {'; '.join(item['reasons'])}\\n"
        f"Books the reader liked: {', '.join(liked_titles) or 'none yet'}\\n"
        "Say in 3 short sentences why this reader may like the book. "
        "Do not tell the ending. Use simple English and plain text without Markdown."
    )
''' + ASK_TEXT + '''

def demo_note(item):
    """Puts the reasons of our own program into a short text."""
    lines = [f"{item['title']} is your best match with {item['score']}%."]
    lines += [f"{reason}." for reason in item["reasons"]]
    return "\\n".join(lines)
''')
    o.replace(V, "from .services.recommender import recommend\n", "from .services.ai import get_note\nfrom .services.recommender import recommend\n")
    o.replace(V, '''        context["result"] = {"items": recommend(books, readings, form.cleaned_data["moods"])}
''', '''        items = recommend(books, readings, form.cleaned_data["moods"])
        liked = [reading.book.title for reading in readings if (reading.rating or 0) >= 4]
        note, source = get_note(items, liked[:5])
        context["result"] = {"items": items, "note": note, "note_source": source}
''')
    f = o.root / "books/templates/books/_result.html"
    o.write("@T@_result.html", '''
{% if result.note %}
<div class="card card-body mb-3 border-2">
  <h2 class="h6">
    Why you may like the first book
    <span class="badge text-bg-light border">
      {% if result.note_source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span>
  </h2>
  {{ result.note|linebreaks }}
</div>
{% endif %}
''' + f.read_text())


LESSON = K.lesson(
    title="Connect the Gemini AI",
    goal="Ask Gemini to explain the best suggestion in friendly words, and use our own reasons when there is no key.",
    outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Handle errors with a fallback"],
    analogy="Our program is a quiet worker who finds the right shelf. Gemini is the friendly guide who tells you about the book. If the guide is on leave, the worker reads his own notes to you.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("books/services/ai.py", "def get_note", 11, "Try Gemini, then demo", ["No key means demo mode.", "Any network or answer problem also ends in demo mode."]),
          ("books/services/ai.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."]),
          ("books/services/ai.py", "def build_prompt", 11, "A clear prompt", ["Our program chooses the book. The AI only explains it.", "We ask it not to tell the ending."])],
    run=RUN, open="http://127.0.0.1:8000/suggest/",
    build=["Install `requests` and `python-dotenv`."] + KEY_STEPS + ["Load `.env` in settings.", "Write `services/ai.py`.", "Show the note in `_result.html`.", PRIVACY_STEP],
    expected=["Without a key: our own reasons with a Demo mode badge", "With a key: a short text with a Written by Gemini AI badge", "The page works even when the internet is off"],
    mistakes=M14,
    task=["Create a .env file and read it in settings.", "Ask Gemini why the reader may like the book.", "Write a demo note from your own reasons.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Change the prompt so the note also asks the reader one question about the book.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Who chooses the book, our program or the AI?", "Our program. The AI only explains the choice."),
          ("Do we send the user's name to Gemini?", "No. Only book titles, genres and moods.")])
