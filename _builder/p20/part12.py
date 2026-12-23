from common import *

SAMPLE = '''
Sample emails for testing. All names and events are invented.
Copy the text of each line into the matching field of the form.

--- 1 ---
Name:    Ms. Joshi
Subject: Project review meeting
Email:   Can we meet on Thursday at 11 am to review your project? Please confirm the time.
Points:  I can come on Thursday at 11 am
         I will bring my laptop and the report

--- 2 ---
Name:    Mr. Nair
Subject: Broken tap in room 12
Email:   The tap in room 12 is broken since Monday. I am unhappy because nobody came to repair it.
Points:  The plumber will come on Tuesday morning
         You can use the tap near room 10 until then

--- 3 ---
Name:    Rohan
Subject: Python exam
Email:   Which chapters are important for the Python exam? How should I prepare?
Points:  Chapters 1 to 6 are important

--- 4 ---
Name:    Meera
Subject: Your notes
Email:   Thank you so much for the notes. They helped me a lot.
Points:  I will share the next chapter on Friday
'''


def code(o):
    o.append(M, '''

class ReceivedEmail(models.Model):
    """An email that the user got and pasted here, with the wishes for the reply."""
    TONES = [("formal", "Formal"), ("friendly", "Friendly"), ("sorry", "Sorry (for a mistake)")]
    LENGTHS = [("short", "Short"), ("normal", "Normal")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_emails"
    )
    sender_name = models.CharField("who wrote to you?", max_length=60)
    subject = models.CharField(max_length=150)
    body = models.TextField("their email")
    key_points = models.TextField("your answer, one point on each line")
    tone = models.CharField(
        "tone of the reply", max_length=10, choices=TONES, default="formal")
    length = models.CharField(
        "length of the reply", max_length=10, choices=LENGTHS, default="normal")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.subject
''')
    o.run("manage.py", "makemigrations", APP, "-n", "received_email")
    o.write("samples/emails.txt", SAMPLE)
    o.replace(F, "from .models import EmailTemplate\n", "from .models import EmailTemplate, ReceivedEmail\n")
    o.replace(F, 'PLACEHOLDERS = {"name", "topic", "points"}\n', 'PLACEHOLDERS = {"name", "topic", "points"}\nMAX_CHARS, MAX_POINTS = 5000, 5\n')
    o.append(F, '''

class ReceivedEmailForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ReceivedEmail
        fields = ["sender_name", "subject", "body", "key_points", "tone", "length"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 6}),
            "key_points": forms.Textarea(attrs={"rows": 3, "placeholder": "I can come at 11 am"}),
        }
        help_texts = {"sender_name": "This name goes into the greeting, for example Ms. Joshi."}

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if len(body) > MAX_CHARS:
            raise forms.ValidationError(f"Please keep the email under {MAX_CHARS} characters.")
        return body

    def clean_key_points(self):
        lines = [line.strip(" -\\t") for line in self.cleaned_data["key_points"].splitlines()]
        lines = [line for line in lines if line]
        if not 1 <= len(lines) <= MAX_POINTS:
            raise forms.ValidationError(f"Please write 1 to {MAX_POINTS} points.")
        return "\\n".join(lines)
''')
    text = (o.root / F).read_text()
    o.replace(V, "import SignUpForm, TemplateForm\n" if "import SignUpForm, TemplateForm" in (o.root / V).read_text() else "import TemplateForm, SignUpForm\n", "import ReceivedEmailForm, SignUpForm, TemplateForm\n")
    o.replace(V, "import EmailTemplate\n", "import EmailTemplate, ReceivedEmail\n")
    o.append(V, '''

@login_required
def inbox(request):
    emails = request.user.received_emails.all()
    return render(request, "mailhelper/inbox.html", {"emails": emails})


@login_required
def received_email_create(request):
    form = ReceivedEmailForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.save(commit=False)
        email.owner = request.user
        email.save()
        messages.success(request, "Email saved.")
        return redirect("received_email_detail", pk=email.pk)
    context = {"form": form, "heading": "Paste an email"}
    return render(request, "mailhelper/form.html", context)


@login_required
def received_email_detail(request, pk):
    email = get_object_or_404(ReceivedEmail, pk=pk, owner=request.user)
    return render(request, "mailhelper/received_email_detail.html", {"email": email})


@login_required
def received_email_delete(request, pk):
    email = get_object_or_404(ReceivedEmail, pk=pk, owner=request.user)
    if request.method == "POST":
        email.delete()
        messages.success(request, "Email deleted.")
        return redirect("inbox")
    return render(request, "mailhelper/confirm_delete.html", {"object": email})
''')
    o.replace(U, "]\n", '''    path("inbox/", views.inbox, name="inbox"),
    path("inbox/add/", views.received_email_create, name="received_email_create"),
    path("inbox/<int:pk>/", views.received_email_detail, name="received_email_detail"),
    path("inbox/<int:pk>/delete/", views.received_email_delete, name="received_email_delete"),
]
''')
    o.write(T + "inbox.html", page("Inbox", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Emails I want to answer</h1>
  <a class="btn btn-brand" href="{% url 'received_email_create' %}">Paste an email</a>
</div>
<div class="list-group">
  {% for email in emails %}
  <a class="list-group-item list-group-item-action" href="{% url 'received_email_detail' email.pk %}">
    <strong>{{ email.subject }}</strong>
    <span class="float-end text-secondary small">{{ email.created_at|date:"d M Y" }}</span>
    <br><span class="text-secondary">{{ email.sender_name }}: {{ email.body|truncatewords:14 }}</span>
  </a>
  {% empty %}
  <p>No emails yet. Paste your first email.</p>
  {% endfor %}
</div>'''))
    o.write(T + "received_email_detail.html", page("Email", '''
<a href="{% url 'inbox' %}">Back to inbox</a>
<div class="card mt-3">
  <div class="card-body">
    <h1 class="h3">{{ email.subject }}</h1>
    <p class="text-secondary">From {{ email.sender_name }}</p>
    {{ email.body|linebreaks }}
    <div class="bg-light rounded p-3 mb-3">
      <h2 class="h6">My answer ({{ email.get_tone_display }}, {{ email.get_length_display|lower }})</h2>
      <p class="keep-lines mb-0">{{ email.key_points }}</p>
    </div>
    <a class="btn btn-outline-danger btn-sm" href="{% url 'received_email_delete' email.pk %}">Delete</a>
  </div>
</div>'''))
    o.append("mailhelper/static/mailhelper/style.css", "\n.keep-lines { white-space: pre-wrap; overflow-wrap: anywhere; }\n")
    first_private_nav(o, "inbox", "Inbox")


LESSON = dict(
    title="Paste an email and choose the reply style",
    goal="Save the email you received together with your main points, the tone and the length.",
    outcomes=["Build a second model with an owner", "Clean text that has many lines", "Make an inbox page for one user"],
    analogy="Tell a friend: here is the letter, here is my answer, please write it politely. The friend needs all three things. Our form collects the same information.",
    concepts=[("Key points", "Your real answer in a few short lines. The app adds only the polite words."),
              ("related_name", "Lets us write `user.received_emails` to get all emails of one user."),
              ("Cleaning", "Removing empty lines and extra marks before the data is saved.")],
    code=[(M, "sender_name = models", 8, "What we need for a reply", ["The text in quotes becomes the label in the form.", "`choices` makes a dropdown for tone and length."]),
          (F, "def clean_key_points", 6, "Clean many lines", ["`splitlines` cuts the text into lines.", "Empty lines and dashes are removed.", "We accept 1 to 5 points."]),
          (V, "def inbox", 3, "Only my emails", ["`request.user.received_emails` can never show another user's email."])],
    run=RUN, open=URL + "inbox/add/",
    build=["Create the `ReceivedEmail` model and migrate.", "Write `ReceivedEmailForm` with two clean methods.", "Add the inbox, add, detail and delete views.", "Create `inbox.html` and `received_email_detail.html`.", "Paste the first email from `samples/emails.txt`."],
    expected=["The form has tone and length dropdowns", "The saved email shows your points in a grey box", "The inbox shows only your own emails"],
    mistakes=[("`NOT NULL constraint failed: owner_id`", "Set `email.owner = request.user` before `save()`."),
              ("Old emails of another user are visible", "Use `request.user.received_emails`, not `ReceivedEmail.objects.all()`."),
              ("All points are in one line on the page", "Use `white-space: pre-wrap` in the CSS.")],
    task=["Create a ReceivedEmail model with an owner.", "Make a form with key points, tone and length.", "Refuse more than 5 points and very long emails.", "Show an inbox with the user's own emails."],
    done=["A pasted email appears in the inbox", "Another user gets a 404 when opening it"],
    extra="Show the number of words of the email on the detail page.",
    quiz=[("Why do we ask for key points?", "The app cannot know your real answer. It only writes it politely."),
          ("What does splitlines do?", "It cuts a text into a list of lines."),
          ("Why must we use made-up emails in a demo?", "Real emails contain private information about other people.")])
code, LESSON = part(code, LESSON)
