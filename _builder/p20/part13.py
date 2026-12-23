from common import *


def code(o):
    o.write("mailhelper/services/__init__.py", "")
    o.write("mailhelper/services/intent.py", '''
"""Guesses what kind of email it is by looking for keywords."""
import re

KEYWORDS = {
    "complaint": ["complaint", "problem", "broken", "unhappy", "not working", "delay", "damaged",
                  "refund", "disappointed", "wrong"],
    "meeting": ["meeting", "meet", "schedule", "appointment", "invitation", "invite", "join us"],
    "leave": ["leave", "absent", "fever", "sick", "holiday"],
    "question": ["question", "doubt", "which", "how", "what", "when", "where", "explain", "could you tell"],
    "thanks": ["thank you", "thanks", "grateful", "appreciate"],
}
SUBJECT_POINTS = 3  # a word in the subject is more important than a word in the text


def find_words(text, words):
    return [word for word in words if re.search(rf"\\b{re.escape(word)}\\b", text, re.IGNORECASE)]


def detect_intent(subject, body):
    """Returns the best intent and the words that were found for it."""
    best, best_score, best_words = "other", 0, []
    for intent, words in KEYWORDS.items():
        in_subject, in_body = find_words(subject, words), find_words(body, words)
        score = SUBJECT_POINTS * len(in_subject) + len(in_body)
        if score > best_score:
            found = list(dict.fromkeys(in_subject + in_body))  # removes duplicates
            best, best_score, best_words = intent, score, found
    return {"intent": best, "words": best_words}
''')
    o.write("mailhelper/services/template_reply.py", '''
"""Writes a reply from an email template and the user's own points."""
import re

GREETINGS = {"formal": "Dear {name},", "friendly": "Hi {name},", "sorry": "Dear {name},"}
CLOSINGS = {"formal": "Yours sincerely,", "friendly": "Best wishes,", "sorry": "Yours sincerely,"}
SORRY_LINE = "I am sorry for the trouble."
BASIC_BODY = "Thank you for your email.\\n\\n{points}"


def choose_template(templates, intent):
    """The user's own template first, then a sample, then a general one."""
    for wanted in (intent, "other"):
        found = [template for template in templates if template.intent == wanted]
        if found:
            return max(found, key=lambda template: (template.owner_id is not None, template.pk))
    return None


def fill(text, values):
    """Replaces {name}, {topic} and {points} in one pass. Other {words} stay."""
    return re.sub(r"\\{(\\w+)\\}", lambda match: values.get(match[1], match[0]), text)


def write_points(key_points):
    lines = [line[0].upper() + line[1:] for line in key_points.splitlines() if line]
    lines = [line if line[-1] in ".!?" else line + "." for line in lines]
    return lines[0] if len(lines) == 1 else "\\n".join("- " + line for line in lines)


def template_reply(email, body, my_name):
    paragraphs = [part.strip() for part in re.split(r"\\n\\s*\\n", body)]
    if email.length == "short":  # keep the first paragraph and the answer
        paragraphs = [p for i, p in enumerate(paragraphs) if i == 0 or "{points}" in p]
    if email.tone == "sorry":
        paragraphs.insert(1, SORRY_LINE)
    topic = re.sub(r"^((re|fwd?):\\s*)+", "", email.subject, flags=re.IGNORECASE)
    values = {"name": email.sender_name, "topic": topic, "points": write_points(email.key_points)}
    ending = f"{CLOSINGS[email.tone]}\\n{my_name}"
    text = fill("\\n\\n".join([GREETINGS[email.tone], *paragraphs]), values) + "\\n\\n" + ending
    return f"Re: {topic}", text
''')
    o.append(F, '''

class ReplyForm(BootstrapMixin, forms.Form):
    email = forms.ModelChoiceField(queryset=ReceivedEmail.objects.none())

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].queryset = user.received_emails.all()
''')
    o.replace(V, "import ReceivedEmailForm, SignUpForm, TemplateForm\nfrom .models import EmailTemplate, ReceivedEmail\n", "import ReceivedEmailForm, ReplyForm, SignUpForm, TemplateForm\nfrom .models import INTENTS, EmailTemplate, ReceivedEmail\nfrom .services.intent import detect_intent\nfrom .services.template_reply import BASIC_BODY, choose_template, template_reply\n")
    o.append(V, '''

@login_required
def write_reply(request):
    form = ReplyForm(request.POST or None, user=request.user, initial=request.GET)
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        guess = detect_intent(email.subject, email.body)
        template = choose_template(EmailTemplate.objects.visible_to(request.user), guess["intent"])
        body = template.body if template else BASIC_BODY
        my_name = request.user.first_name or request.user.username.title()
        subject, text = template_reply(email, body, my_name)
        context["result"] = {
            "email": email, "get_intent_display": dict(INTENTS)[guess["intent"]],
            "words": guess["words"], "template_name": template.name if template else "Basic text",
            "subject": subject, "text": text,
        }
    return render(request, "mailhelper/write_reply.html", context)
''')
    o.replace(U, "]\n", '''    path("reply/", views.write_reply, name="write_reply"),
]
''')
    o.write(T + "write_reply.html", page("Write a reply", '''
<div class="row g-4">
  <div class="col-lg-4">
    <h1 class="h3">Write a reply</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "mailhelper/_fields.html" %}
      <button class="btn btn-brand" type="submit">Write my reply</button>
    </form>
    <p class="mt-3">New email? <a href="{% url 'received_email_create' %}">Paste an email</a></p>
  </div>
  <div class="col-lg-8">
    {% if result %}
      {% include "mailhelper/_result.html" %}
    {% else %}
      <p class="text-secondary mt-lg-5">Choose an email. Your reply will appear here.</p>
    {% endif %}
  </div>
</div>'''))
    o.write(T + "_result.html", '''
<div class="card card-body mb-3">
  <h2 class="h6">Your reply</h2>
  <p class="border-bottom pb-2"><strong>Subject:</strong> <span id="reply-subject">{{ result.subject }}</span></p>
  <p class="keep-lines" id="reply-text">{{ result.text }}</p>
  <p class="text-secondary small mb-0">Read it before you use it. This app never sends an email.</p>
</div>
<div class="card card-body">
  <h2 class="h6">How was it written?</h2>
  <p class="mb-1">Kind of email: <strong>{{ result.get_intent_display }}</strong></p>
  <p class="mb-1">Words found:
    {% for word in result.words %}<span class="badge text-bg-light border">{{ word }}</span> {% empty %}none, so we used a general reply{% endfor %}
  </p>
  <p class="mb-0">Email template: {{ result.template_name }}</p>
</div>
''')
    o.replace(T + "received_email_detail.html", '''    <a class="btn btn-outline-danger btn-sm"''', '''    <a class="btn btn-brand btn-sm" href="{% url 'write_reply' %}?email={{ email.pk }}">Write a reply</a>
    <a class="btn btn-outline-danger btn-sm"''')
    nav(o, "Inbox", "write_reply", "Reply")


LESSON = dict(
    title="Main logic: understand the email and fill a template",
    goal="Guess the kind of email from keywords, choose a fitting template and fill in the user's points.",
    outcomes=["Score a text with keywords", "Fill placeholders safely", "Change the greeting and ending by tone"],
    analogy="A post office worker reads a few words on an envelope and puts it in the right box. Our app looks for a few words and takes the right template.",
    concepts=[("Intent", "What the writer wants, such as a meeting or an answer."),
              ("Placeholder", "An empty place such as `{points}` that is filled later."),
              ("Score", "Points for each keyword. A word in the subject gives 3 points, a word in the text gives 1.")],
    code=[("mailhelper/services/intent.py", "    best, best_score", 8, "Find the best intent", ["Each kind of email gets a score.", "Only a higher score wins, so no words means `other`.", "We keep the found words to show the reason."]),
          ("mailhelper/services/template_reply.py", "def fill", 3, "Fill the empty places", ["`values.get` returns our text, or leaves unknown words unchanged.", "We do not use `str.format` with text from users. It can crash or show secret values."]),
          ("mailhelper/services/template_reply.py", "    paragraphs = [part", 5, "Length and tone", ["Short keeps the first paragraph and the answer.", "The tone sorry adds one more line."])],
    run=RUN, open=URL + "reply/",
    build=["Write `services/intent.py` with a word list for each kind of email.", "Write `services/template_reply.py`.", "Create `ReplyForm`, the `write_reply` view and the URL.", "Create `write_reply.html` and `_result.html`.", "Test with the emails in `samples/emails.txt`."],
    expected=["The email about a project review is found as Meeting", "Your points are in the middle of the reply", "The page shows the words that were found"],
    mistakes=[("Every email is a thank you note", "Many emails end with thank you. Give more points to words in the subject."),
              ("`show` is found as the word `how`", "Use `\\b` around the word, so only full words match."),
              ("`{points}` is still in the reply", "The name in the template and in `values` must be the same.")],
    task=["Make a list of keywords for four kinds of email.", "Write a function that returns the kind and the found words.", "Fill {name}, {topic} and {points} in a template.", "Use a different greeting for each tone."],
    done=["A meeting email gets the meeting template", "Your own template is used before the sample"],
    extra="Let the user correct the kind of email with a dropdown before the reply is written.",
    quiz=[("Why do words in the subject get more points?", "The subject says what the email is about."),
          ("What happens when no keyword is found?", "The kind is other and the general template is used."),
          ("Can keywords understand every email?", "No. They only know the words in our lists, so the user must check.")])
code, LESSON = part(code, LESSON)
