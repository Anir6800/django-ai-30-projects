from common import AI_CONCEPTS, AI_CORE, AI_MISTAKES, PHOTO_PART, ai_build, ai_settings, lesson
from text import P

T = "captions/templates/captions/"

def code(o):
    V = "captions/views.py"
    ai_settings(o)
    o.write("captions/services/ai.py", '''
"""Captions and hashtags from Gemini, with a demo mode that needs no key."""
import base64
import json
import logging
import re

import requests
from django.conf import settings

from .caption_maker import make_captions, make_hashtags

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
SCHEMA = {
    "type": "object",
    "properties": {
        "captions": {"type": "array", "items": {"type": "string"}},
        "hashtags": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["captions", "hashtags"],
}


def suggest(post, facts):
    """Returns (captions, hashtags, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": build_prompt(post)}
            answer = ask_gemini([question, photo_part(post.photo)], SCHEMA)
            return *check_answer(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    captions = make_captions(post.title, post.mood, facts)
    return captions, make_hashtags(post.topic, post.mood, facts), "demo"


def build_prompt(post):
    return (
        f"Write 3 different captions for this photo. Title: {post.title}. "
        f"Topic: {post.topic.name}. Mood: {post.get_mood_display()}. "
        "Use simple English and at most 20 words for each caption. "
        "Also give 8 short hashtags. Describe only what you can see. "
        "Do not guess the name, age, religion or caste of any person."
    )


def check_answer(data):
    """AI answers can have another shape, so we check them first."""
    if not isinstance(data, dict):
        raise ValueError("Unexpected answer")
    lists = [data.get("captions"), data.get("hashtags")]
    if not all(isinstance(x, list) and all(isinstance(y, str) for y in x) for x in lists):
        raise ValueError("Unexpected answer")
    captions = [text.strip()[:300] for text in lists[0] if text.strip()][:3]
    words = [re.sub(r"\\W", "", tag.lower()) for tag in lists[1]]
    hashtags = [f"#{word[:28]}" for word in dict.fromkeys(words) if word][:10]
    if len(captions) < 3 or not hashtags:
        raise ValueError("The answer is too short")
    return captions, hashtags
''' + PHOTO_PART + AI_CORE)
    o.replace(V, "from .services.caption_maker import make_captions, make_hashtags\n", "from .services.ai import suggest\n")
    o.replace(V, '''    result = {
        "facts": facts,
        "captions": make_captions(post.title, post.mood, facts),
        "hashtags": make_hashtags(post.topic, post.mood, facts),
    }
''', '''    captions, hashtags, source = suggest(post, facts)
    result = {"facts": facts, "captions": captions, "hashtags": hashtags, "source": source}
''')
    o.replace(T + "suggestion.html", '''Captions for "{{ post.title }}"</h1>
''', '''Captions for "{{ post.title }}"
  <span class="badge text-bg-light border fs-6">
    {% if result.source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
  </span>
</h1>
<p class="text-secondary">
  {% if result.source == "gemini" %}AI can make mistakes. Read the caption before you use it.
  {% else %}These are ready sentences, filled with your title and the light and colour of the photo.{% endif %}
</p>
''')
    o.replace(T + "post_detail.html", '''Suggest captions</button>
''', '''Suggest captions</button>
      <div class="form-text">With a Gemini key, this sends your photo, title, topic and mood to Google. Demo mode sends nothing.</div>
''')

LESSON = lesson(
    title="Captions from Gemini AI",
    goal="Let Gemini look at the photo and write captions, and use our own sentences when there is no key or internet.",
    outcomes=["Send a photo to an AI API", "Ask for the answer as JSON", "Check the AI answer before using it"],
    analogy="Our ready sentences are like greeting cards from a shop. Gemini is like a friend who looks at your photo and writes a new card. If the friend is busy, the shop card still works.",
    concepts=AI_CONCEPTS,
    code=[("captions/services/ai.py", "def suggest", 12, "Try Gemini, then demo", ["The question and the photo travel together.", "No key, no internet or a strange answer all end in demo mode."]),
          ("captions/services/ai.py", "def build_prompt", 9, "A clear and safe prompt", ["We send the topic and mood, so the captions fit.", "We ask the AI not to guess private things about people."]),
          ("captions/services/ai.py", "SCHEMA = {", 8, "Tell the AI the shape of the answer", ["We want two lists: captions and hashtags.", "`check_answer` still checks everything, because an AI can make mistakes."])],
    open="http://127.0.0.1:8000/posts/",
    build=ai_build(P, "Show the source badge in `suggestion.html`."),
    expected=["Without a key: our own sentences with a Demo mode badge", "With a key: three captions about the real photo with a Written by Gemini AI badge", "The page works even when the internet is off"],
    mistakes=AI_MISTAKES,
    task=["Create a .env file and read it in settings.", "Send the photo and a question to Gemini.", "Check that the answer has three captions and some hashtags.", "Show on the page which source was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Let the user choose the language of the caption, for example Hindi or Marathi.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Why do we ask for JSON?", "Python can read the lists directly and does not have to search in a long text."),
          ("Does demo mode look at what is in the photo?", "No. It uses only the title, topic, mood, light and colours.")])
