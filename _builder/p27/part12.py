import kit
from kit import F, T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.append(F, '''

class PracticeForm(BootstrapMixin, forms.Form):
    said = forms.CharField(
        label="What the browser heard", max_length=300,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    by_voice = forms.BooleanField(required=False, widget=forms.HiddenInput())
''')
    o.replace(V, "import PhraseForm, SignUpForm\n", "import PhraseForm, PracticeForm, SignUpForm\n")
    o.append(V, '''

@login_required
def phrase_practice(request, pk):
    phrase = get_object_or_404(Phrase.objects.visible_to(request.user), pk=pk)
    form = PracticeForm(request.POST or None)
    context = {"phrase": phrase, "form": form}
    if request.method == "POST" and form.is_valid():
        context["said"] = form.cleaned_data["said"]
    return render(request, "speaking/practice.html", context)
''')
    o.replace(U, '''name="phrase_delete"),
''', '''name="phrase_delete"),
    path("phrases/<int:pk>/practice/", views.phrase_practice, name="phrase_practice"),
''')
    o.replace(T + "phrase_detail.html", '''    <p>{{ phrase.meaning }}</p>
''', '''    <p>{{ phrase.meaning }}</p>
    <a class="btn btn-brand btn-sm" href="{% url 'phrase_practice' phrase.pk %}">Practise</a>
''')
    o.write(T + "practice.html", '''
{% extends "speaking/base.html" %}
{% load static %}

{% block title %}Practise | Speak Better{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <a href="{% url 'phrase_list' %}">Back to phrases</a>
    <div class="card card-body my-3 text-center">
      <p class="text-secondary mb-1">{{ phrase.language }} | {{ phrase.get_level_display }}</p>
      <h1 class="h3" lang="{{ phrase.language.code }}">{{ phrase.text }}</h1>
      <p>{{ phrase.meaning }}</p>
      <div class="d-flex flex-wrap justify-content-center gap-2">
        <button class="btn btn-outline-secondary" type="button" id="listen">1. Listen</button>
        <button class="btn btn-outline-secondary" type="button" id="mic">2. Speak</button>
      </div>
      <p class="small mt-2 mb-0" id="message" aria-live="polite"></p>
    </div>
    <form method="post" class="card card-body" id="practice"
          data-lang="{{ phrase.language.code }}" data-text="{{ phrase.text }}">
      {% csrf_token %}
      {{ form.by_voice }}
      <label class="form-label fw-semibold" for="id_said">What you said (speak, or type it)</label>
      {{ form.said }}
      {{ form.said.errors }}
      <button class="btn btn-brand mt-3" type="submit">3. Check</button>
    </form>
    {% if said %}
      <div class="card card-body mt-3">
        <h2 class="h6">We received</h2>
        <p class="mb-0" lang="{{ phrase.language.code }}">{{ said }}</p>
      </div>
    {% endif %}
    <p class="small text-secondary mt-3">
      Speak uses your browser's speech recognition. It does not work in every browser, and the
      browser may send your voice to its maker's servers. We save only the text. You can always type.
    </p>
  </div>
</div>
{% endblock %}

{% block scripts %}<script src="{% static 'speaking/speech.js' %}"></script>{% endblock %}
''')
    o.write("speaking/static/speaking/speech.js", '''
// Listen and Speak buttons. Typing always works, even when these do not.
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const form = document.getElementById("practice");
const listen = document.getElementById("listen");
const mic = document.getElementById("mic");
const message = document.getElementById("message");
let recorder = null;

function playPhrase() {
  const speech = new SpeechSynthesisUtterance(form.dataset.text);
  speech.lang = form.dataset.lang;
  speech.rate = 0.8; // a little slower than normal
  const short = form.dataset.lang.slice(0, 2);
  const hasVoice = speechSynthesis.getVoices().some((v) => v.lang.startsWith(short));
  message.textContent = hasVoice ? "" : "Your device may have no voice for this.";
  speechSynthesis.cancel(); // stop the old sound first
  speechSynthesis.speak(speech);
}

function startListening() {
  recorder = new Recognition();
  recorder.lang = form.dataset.lang;
  recorder.onresult = (event) => {
    document.getElementById("id_said").value = event.results[0][0].transcript;
    document.getElementById("id_by_voice").value = "true";
    message.textContent = "Done. Press Check.";
  };
  recorder.onerror = (event) => {
    message.textContent = event.error === "not-allowed"
      ? "The microphone is blocked. Allow it in the browser, or type the words."
      : "Speech did not work. Try again, or type the words.";
  };
  recorder.onend = () => { recorder = null; mic.textContent = "2. Speak"; };
  recorder.start();
  mic.textContent = "Stop";
  message.textContent = "Listening. Say the phrase now.";
}

if ("speechSynthesis" in window) {
  speechSynthesis.getVoices(); // some browsers load the voices only after the first call
  listen.addEventListener("click", playPhrase);
} else {
  listen.disabled = true;
}

if (Recognition) {
  mic.addEventListener("click", () => (recorder ? recorder.stop() : startListening()));
} else {
  mic.disabled = true;
  message.textContent = "This browser has no speech recognition. Please type the words.";
}
''')


LESSON = dict(
    title="Listen and speak in the browser",
    goal="Play a phrase with a computer voice and turn the student's speech into text.",
    outcomes=["Use the browser's text-to-speech", "Use the browser's speech recognition", "Always keep a typing option"],
    analogy="Think of a friend on the phone. First the friend says the phrase, then you repeat it, and the friend writes down what was heard. If the line is bad, you send a text message instead.",
    concepts=[("Speech synthesis", "The browser reads text aloud with a computer voice."),
              ("Speech recognition", "The browser turns your voice into text."),
              ("Language code", "hi-IN means Hindi in India. Both features need the right code.")],
    code=[("speaking/static/speaking/speech.js", "function playPhrase", 10, "Read the phrase aloud", ["The phrase and the language come from `data-` attributes.", "`rate = 0.8` speaks slowly, which is good for learners.", "We warn the user when there is no voice."]),
          ("speaking/static/speaking/speech.js", "recorder.onresult", 5, "Save what was heard", ["The best guess is `results[0][0]`.", "The text goes into the same box used for typing."]),
          ("speaking/views.py", "def phrase_practice", 7, "The practice view", ["The view receives only text, never sound.", "Voice and typing arrive in the same field."])],
    run=kit.RUN, open="http://127.0.0.1:8000/phrases/1/practice/",
    build=["Create `PracticeForm`.", "Write the `phrase_practice` view and URL.", "Create `practice.html` with Listen, Speak and Check.", "Write `speech.js`.", "Test by typing first, then use Speak in Chrome or Edge.", "Tell users: the browser may send their voice to its maker's servers."],
    expected=["Listen reads the phrase aloud, if your device has the voice", "Speak fills the box, or a message asks you to type", "Check shows the text that was received"],
    mistakes=[("The microphone does nothing", "Allow the microphone. It needs `127.0.0.1`, `localhost` or an HTTPS address."),
              ("Hindi is read by an English voice", "Install a Hindi voice in your computer's language settings."),
              ("`This browser has no speech recognition`", "Type the words, or try Chrome or Edge.")],
    task=["Add a Listen button that reads the phrase.", "Add a Speak button that fills the text box.", "Let the user type when speech does not work.", "Show the received text on the page."],
    done=["The page works by typing only", "The page tells users where their voice may go"],
    extra="Add a Slow button that reads the phrase with rate 0.5.",
    quiz=[("Why must typing always work?", "Not every browser supports speech recognition, and some users cannot speak."),
          ("Which feature reads text aloud?", "Speech synthesis."),
          ("Do we save the voice recording?", "No. Our app receives and saves only text.")])
