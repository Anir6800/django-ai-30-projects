from common import *


def code(o):
    o.append(M, '''

class Reply(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="replies"
    )
    email = models.ForeignKey(ReceivedEmail, on_delete=models.CASCADE)
    subject = models.CharField(max_length=160)
    text = models.TextField("reply")
    intent = models.CharField(max_length=12, choices=INTENTS)
    words = models.JSONField(default=list)
    template_name = models.CharField(max_length=80)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.subject
''')
    o.run("manage.py", "makemigrations", APP, "-n", "reply")
    o.write("mailhelper/services/reply_writer.py", '''
"""Writes one full reply and saves it."""
from mailhelper.models import EmailTemplate, Reply

from .ai import write_with_ai
from .intent import detect_intent
from .template_reply import BASIC_BODY, choose_template, template_reply


def run_reply(user, email):
    guess = detect_intent(email.subject, email.body)
    template = choose_template(EmailTemplate.objects.visible_to(user), guess["intent"])
    body = template.body if template else BASIC_BODY
    my_name = user.first_name or user.username.title()
    subject, demo_text = template_reply(email, body, my_name)
    text, source = write_with_ai(email, my_name, demo_text)
    return Reply.objects.create(
        owner=user, email=email, subject=subject, text=text, source=source,
        intent=guess["intent"], words=guess["words"],
        template_name=template.name if template else "Basic text",
    )
''')
    text = (o.root / V).read_text(); i = text.index('    context = {"form": form}\n    if request'); end = '    return render(request, "mailhelper/write_reply.html", context)\n'
    o.replace(V, text[i:text.index(end) + len(end)], '''    if request.method == "POST" and form.is_valid():
        reply = run_reply(request.user, form.cleaned_data["email"])
        return redirect("reply_detail", pk=reply.pk)
    return render(request, "mailhelper/write_reply.html", {"form": form})
''')
    o.replace(V, '''import ReceivedEmailForm, ReplyForm, SignUpForm, TemplateForm
from .models import INTENTS, EmailTemplate, ReceivedEmail
from .services.ai import write_with_ai
from .services.intent import detect_intent
from .services.template_reply import BASIC_BODY, choose_template, template_reply
''', '''import EditReplyForm, ReceivedEmailForm, ReplyForm, SignUpForm, TemplateForm
from .models import EmailTemplate, ReceivedEmail, Reply
from .services.reply_writer import run_reply
''')
    o.replace(F, "import EmailTemplate, ReceivedEmail\n", "import EmailTemplate, ReceivedEmail, Reply\n")
    o.append(F, '''

class EditReplyForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reply
        fields = ["subject", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 12})}
''')
    o.write(T + "write_reply.html", page("Write a reply", '''
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Write a reply</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "mailhelper/_fields.html" %}
      <button class="btn btn-brand" type="submit">Write my reply</button>
    </form>
    <p class="mt-3">New email? <a href="{% url 'received_email_create' %}">Paste an email</a></p>
  </div>
</div>'''))
    history(o, ["To", "Subject", "Kind"], ["{{ reply.email.sender_name }}", "{{ reply.subject }}", "{{ reply.get_intent_display }}"],
            '''<a href="{% url 'write_reply' %}">Write a reply</a>''', "Reply", related='"email"', detail_title='''
<h1 class="h3 mt-3">Reply to {{ result.email.sender_name }}</h1>
<p class="text-secondary">
  {{ result.email.get_tone_display }}, {{ result.email.get_length_display|lower }} | {{ result.created_at|date:"d M Y, h:i A" }}
</p>''')
    o.append(V, '''

@login_required
def reply_update(request, pk):
    reply = get_object_or_404(Reply, pk=pk, owner=request.user)
    form = EditReplyForm(request.POST or None, instance=reply)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Reply updated.")
        return redirect("reply_detail", pk=reply.pk)
    context = {"form": form, "heading": "Change the reply"}
    return render(request, "mailhelper/form.html", context)
''')
    o.replace(U, '''    path("history/<int:pk>/delete/",''', '''    path("history/<int:pk>/edit/", views.reply_update, name="reply_update"),
    path("history/<int:pk>/delete/",''')
    o.replace(T + "reply_detail.html", '{% extends "mailhelper/base.html" %}\n', '{% extends "mailhelper/base.html" %}\n{% load static %}\n')
    o.replace(T + "_result.html", '''  <p class="text-secondary small mb-0">Read it''', '''  <div class="mb-2">
    <button class="btn btn-brand btn-sm" type="button" id="copy-button">Copy reply</button>
    <a class="btn btn-outline-secondary btn-sm" href="{% url 'reply_update' result.pk %}">Change it</a>
  </div>
  <p class="text-secondary small mb-0">Read it''')
    o.write("mailhelper/static/mailhelper/copy.js", '''
const button = document.getElementById("copy-button");

button.addEventListener("click", async () => {
  try {
    const reply = document.getElementById("reply-text").textContent;
    await navigator.clipboard.writeText(reply);
    button.textContent = "Copied";
  } catch {
    button.textContent = "Select the text and press Ctrl+C";
  }
});
''')
    o.append(T + "reply_detail.html", '''
{% block scripts %}<script src="{% static 'mailhelper/copy.js' %}"></script>{% endblock %}
''')
    o.replace(A, "import EmailTemplate\n", "import EmailTemplate, Reply\n")
    o.append(A, '''

@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ["id", "owner", "intent", "source", "created_at"]
''')


LESSON = dict(
    title="Save, change and copy replies",
    goal="Save every reply so users can change it, copy it into their mail app and find it again later.",
    outcomes=["Move shared logic to a service", "Let the user correct a saved result", "Add a Copy button with JavaScript"],
    analogy="A good secretary writes a letter, but does not post it. You read it, change a word and sign it. Our app also gives you the last decision.",
    concepts=[("Service function", "One function that does the full job, used by pages and later by the API."),
              ("JSONField", "One column that can keep a Python list, such as the found words."),
              ("Human check", "A person reads the text before it is used. The app never sends mail.")],
    code=[("mailhelper/services/reply_writer.py", "def run_reply", 7, "One function for the full job", ["Guess the kind, choose a template, fill it.", "Gemini writes the text if there is a key."]),
          (V, "def reply_update", 9, "Change a saved reply", ["Only the owner can open this page.", "The same `form.html` is used again."]),
          ("mailhelper/static/mailhelper/copy.js", 'button.addEventListener', 9, "The Copy button", ["`clipboard` puts the text in the copy memory of the computer.", "If the browser says no, the button tells the user what to do."])],
    run=RUN, open=URL + "reply/",
    build=["Create the `Reply` model and migrate.", "Write `services/reply_writer.py`.", "Make the `write_reply` view save and redirect.", "Add list, detail, edit and delete pages.", "Add the Copy button and a History link."],
    expected=["After writing you go to a saved reply page", "Change it opens a form with the reply inside", "Copy reply puts the text on the clipboard"],
    mistakes=[("`no such table: mailhelper_reply`", "Run `makemigrations` and `migrate`."),
              ("Replies of all users are visible", "Use `request.user.replies`, not `Reply.objects.all()`."),
              ("Copy does not work", "Browsers allow it only on `localhost`, `127.0.0.1` or HTTPS pages.")],
    task=["Create a Reply model that stores the subject and the text.", "Save every reply automatically.", "Add a page where the user can change the reply.", "Add a button that copies the reply."],
    done=["A changed reply stays changed after a refresh", "Another user cannot open your reply"],
    extra="Add a Mark as sent button, so the user knows which replies are finished.",
    quiz=[("Why does our app not send the email itself?", "A person should read every reply first. Sending also needs a mail account and its password."),
          ("Why do we have both ReplyForm and EditReplyForm?", "The first chooses an email. The second changes a saved reply."),
          ("Why use select_related in the history?", "To avoid a separate query for each row.")])
code, LESSON = part(code, LESSON)
