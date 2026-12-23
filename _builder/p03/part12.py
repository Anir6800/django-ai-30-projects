import kit
from kit import B, F, M, T, U, V
from text import K

ANSWERS = '''
What is the difference between a list and a tuple? :: A list is mutable, so we can add or remove items after we make it. A tuple is immutable. A list uses square brackets and a tuple uses round brackets. I use a tuple for fixed data such as days of the week.
What is a dictionary in Python and when do you use it? :: A dictionary stores data as a key and a value. I basically use it for student marks, where the roll number is the key and the marks are the value. Finding one item is very fast.
What is a function and why do we use functions? :: A function is a small block of code with a name. We write it once with def and use it again many times. It can take an argument and return an answer.
Explain exception handling in Python. :: We put risky code inside try. If an error happens, the except block runs, so the program does not stop. I used it in my calculator project to handle division by zero.
What is a Django model? :: A Django model is a Python class that becomes a table in the database. Each field becomes one column. After changing it we run makemigrations and migrate.
What is a virtual environment and why is it useful? :: Um, it is a private box for the packages of one project. It keeps projects separate, so one project can use an old version and another can use a new version.
What is a decorator in Python? :: A decorator is a function that adds extra work to another function without changing its code. In my Django project I used login_required.
What is the difference between GET and POST requests? :: GET is used to read a page and the data is visible in the URL. POST is used to save data. In Django a POST form also needs a csrf token.
'''


def code(o):
    o = K.ops(o)
    o.append(M, '''

class Interview(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interviews"
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.role} interview"


class Answer(models.Model):
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name="answers")
    number = models.PositiveSmallIntegerField()
    # We copy the question, so editing it later does not change old interviews.
    question_text = models.CharField(max_length=250)
    key_points = models.TextField()
    text = models.TextField("your answer", blank=True)
    by_voice = models.BooleanField(default=False)
    answered = models.BooleanField(default=False)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"{self.number}. {self.question_text}"
''')
    o.run("manage.py", "makemigrations", "interview", "-n", "interview_answer")
    o.write("interview/services/__init__.py", "")
    o.write("interview/services/session.py", '''
"""Starts an interview and finds the next question."""
import random

from interview.models import Answer, Interview

QUESTIONS_PER_INTERVIEW = 5


def start_interview(user, role, questions):
    questions = list(questions)
    count = min(QUESTIONS_PER_INTERVIEW, len(questions))
    chosen = random.sample(questions, count)  # random, without repeating
    interview = Interview.objects.create(owner=user, role=role)
    Answer.objects.bulk_create([
        Answer(interview=interview, number=number,
               question_text=question.text, key_points=question.key_points)
        for number, question in enumerate(chosen, start=1)
    ])
    return interview


def next_answer(interview):
    return interview.answers.filter(answered=False).first()
''')
    o.replace(F, "import Question\n", "import Answer, Question, Role\n")
    o.append(F, '''

class StartForm(BootstrapMixin, forms.Form):
    role = forms.ModelChoiceField(queryset=Role.objects.all())
    level = forms.ChoiceField(choices=[("", "Any level")] + Question.LEVELS, required=False)

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        data = super().clean()
        questions = Question.objects.visible_to(self.user).filter(role=data.get("role"))
        if data.get("level"):
            questions = questions.filter(level=data["level"])
        if data.get("role") and not questions.exists():
            raise forms.ValidationError("No questions found. Please choose another level.")
        data["questions"] = questions
        return data


class AnswerForm(BootstrapMixin, forms.ModelForm):
    text = forms.CharField(
        label="Your answer", required=False, max_length=3000,
        widget=forms.Textarea(attrs={"rows": 7}),
        help_text="Leave it empty to skip this question.",
    )

    class Meta:
        model = Answer
        fields = ["text", "by_voice"]
        widgets = {"by_voice": forms.HiddenInput()}
''')
    o.replace(V, "import QuestionForm, SignUpForm\nfrom .models import Question\n", "import AnswerForm, QuestionForm, SignUpForm, StartForm\nfrom .models import Interview, Question\nfrom .services.session import next_answer, start_interview\n")
    o.append(V, '''

@login_required
def interview_start(request):
    form = StartForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        interview = start_interview(request.user, data["role"], data["questions"])
        return go_next(interview)
    context = {"form": form, "heading": "Start an interview", "button": "Start"}
    return render(request, "interview/form.html", context)


def go_next(interview):
    """Opens the next question, or the result when no question is left."""
    answer = next_answer(interview)
    if answer:
        return redirect("interview_question", pk=interview.pk, number=answer.number)
    return redirect("interview_detail", pk=interview.pk)


@login_required
def interview_question(request, pk, number):
    interview = get_object_or_404(Interview, pk=pk, owner=request.user)
    answer = get_object_or_404(interview.answers, number=number)
    form = AnswerForm(request.POST or None, instance=answer)
    if request.method == "POST" and form.is_valid():
        answer = form.save(commit=False)
        answer.answered = True
        answer.save()
        return go_next(interview)
    context = {"form": form, "answer": answer, "total": interview.answers.count()}
    return render(request, "interview/interview_question.html", context)


@login_required
def interview_detail(request, pk):
    interview = get_object_or_404(Interview, pk=pk, owner=request.user)
    context = {"interview": interview, "answers": interview.answers.all()}
    return render(request, "interview/interview_detail.html", context)
''')
    o.replace(U, '''name="question_delete"),
''', '''name="question_delete"),
    path("interviews/start/", views.interview_start, name="interview_start"),
    path("interviews/<int:pk>/", views.interview_detail, name="interview_detail"),
    path("interviews/<int:pk>/question/<int:number>/", views.interview_question,
         name="interview_question"),
''')
    o.write(T + "interview_question.html", '''
{% extends "interview/base.html" %}
{% load static %}

{% block title %}Question {{ answer.number }} | Mock Interview Room{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <p class="text-secondary mb-1">Question {{ answer.number }} of {{ total }}</p>
    <h1 class="h3">{{ answer.question_text }}</h1>
    <form method="post" class="card card-body mt-3">
      {% csrf_token %}
      {{ form.by_voice }}
      <label class="form-label fw-semibold" for="id_text">Type your answer, or press Speak</label>
      {{ form.text }}
      <div class="form-text">{{ form.text.help_text }}</div>
      {{ form.text.errors }}
      <div class="d-flex flex-wrap align-items-center gap-2 mt-3">
        <button class="btn btn-outline-secondary" type="button" id="mic" data-lang="en-IN">Speak</button>
        <button class="btn btn-brand" type="submit">Save and continue</button>
      </div>
      <p class="small mt-2 mb-0" id="mic-status" aria-live="polite"></p>
    </form>
    <p class="small text-secondary mt-3">
      Speak uses your browser's speech recognition. It does not work in every browser, and the
      browser may send your voice to its maker's servers. We save only the text. You can always type.
    </p>
  </div>
</div>
{% endblock %}

{% block scripts %}<script src="{% static 'interview/voice.js' %}"></script>{% endblock %}
''')
    o.write("interview/static/interview/voice.js", '''
// Browser speech recognition. Typing always works, even when this does not.
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const button = document.getElementById("mic");
const message = document.getElementById("mic-status");
const box = document.getElementById("id_text");
let recorder = null;

function addWords(event) {
  for (let i = event.resultIndex; i < event.results.length; i++) {
    if (!event.results[i].isFinal) continue;
    box.value = (box.value + " " + event.results[i][0].transcript).trim();
    document.getElementById("id_by_voice").value = "true";
  }
}

function startListening() {
  recorder = new Recognition();
  recorder.lang = button.dataset.lang;
  recorder.continuous = true;
  recorder.onresult = addWords;
  recorder.onerror = (event) => {
    message.textContent = event.error === "not-allowed"
      ? "The microphone is blocked. Allow it in the browser, or type your answer."
      : "Speech did not work. Please type your answer.";
  };
  recorder.onend = () => { recorder = null; button.textContent = "Speak"; };
  recorder.start();
  button.textContent = "Stop";
  message.textContent = "Listening. Your words appear in the box.";
}

if (Recognition) {
  button.addEventListener("click", () => {
    if (recorder) {
      recorder.stop();
      message.textContent = "Stopped. Check the text before you save.";
    } else {
      startListening();
    }
  });
} else {
  button.disabled = true;
  message.textContent = "This browser has no speech recognition. Please type your answer.";
}
''')
    o.write(T + "interview_detail.html", '''
{% extends "interview/base.html" %}

{% block title %}Result | Mock Interview Room{% endblock %}

{% block content %}
<h1 class="h3">{{ interview }}</h1>
{% for answer in answers %}
<div class="card card-body mb-3">
  <h2 class="h6">{{ answer }}</h2>
  <p class="mb-0">{{ answer.text|default:"Skipped" }}</p>
  {% if answer.by_voice %}<small class="text-secondary">Answered by voice</small>{% endif %}
</div>
{% endfor %}
<a class="btn btn-brand" href="{% url 'interview_start' %}">Start a new interview</a>
{% endblock %}
''')
    kit.nav_block(o, "Interview", "interview_start")
    o.replace("interview/admin.py", "import Question, Role", "import Interview, Question, Role")
    o.append("interview/admin.py", '''

@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ["role", "owner", "created_at"]
''')
    o.write("samples/sample_answers.txt", ANSWERS)


LESSON = dict(
    title="Interview session with voice answers",
    goal="Ask five random questions, one by one, and accept each answer by voice or typing.",
    outcomes=["Build a flow with several pages", "Use the browser's speech recognition", "Always keep a typing option"],
    analogy="An interview is like a queue at a counter. One question comes forward, you answer it, and the next one is called. When the queue is empty, you get your result.",
    concepts=[("Speech recognition", "A browser feature that turns your voice into text."),
              ("Snapshot", "A copy of the question, saved with the answer, so old results never change."),
              ("Progressive enhancement", "The page works by typing. Voice is an extra for browsers that have it.")],
    code=[("interview/services/session.py", "def start_interview", 12, "Pick five questions", ["`random.sample` never picks the same question twice.", "`bulk_create` saves all five rows in one step."]),
          ("interview/static/interview/voice.js", "function addWords", 7, "Put spoken words in the box", ["The browser sends pieces of text.", "We use only final pieces, not guesses.", "The user can correct the text before saving."]),
          ("interview/views.py", "def go_next", 6, "Move to the next question", ["The first unanswered question is opened.", "When none is left, the result page opens."])],
    run=kit.RUN, open="http://127.0.0.1:8000/interviews/start/",
    build=["Create the `Interview` and `Answer` models and migrate.", "Write `services/session.py`.", "Create `StartForm` and `AnswerForm`.", "Write the start, question and result views with URLs.", "Create the templates and `voice.js`.", "Test with typing first, then with Speak in Chrome or Edge.", "Tell users: the browser may send their voice to its maker's servers."],
    expected=["Start opens Question 1 of 5", "Speak fills the box, or a message asks you to type", "After question 5 you see all your answers"],
    mistakes=[("The microphone does nothing", "Allow the microphone. It needs `127.0.0.1`, `localhost` or an HTTPS address."),
              ("`This browser has no speech recognition`", "Type the answer, or try Chrome or Edge."),
              ("An old answer changed after editing a question", "Copy the question text into `Answer`. Do not only link to it.")],
    task=["Create Interview and Answer models.", "Start an interview with 5 random questions of one role.", "Show one question at a time and save the answer.", "Add a Speak button, and a clear message when it does not work."],
    done=["An interview works from start to end by typing only", "Another user cannot open your interview", "The page tells users where their voice may go"],
    extra="Show a timer that counts how many seconds the student has used.",
    quiz=[("Why must typing always work?", "Not every browser supports speech recognition, and some users cannot speak."),
          ("What does random.sample do?", "It picks different items at random."),
          ("Do we save the voice recording?", "No. Our app saves only the text.")])
