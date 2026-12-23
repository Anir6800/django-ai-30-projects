from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ReceivedEmailForm, ReplyForm, SignUpForm, TemplateForm
from .models import INTENTS, EmailTemplate, ReceivedEmail
from .services.ai import write_with_ai
from .services.intent import detect_intent
from .services.template_reply import BASIC_BODY, choose_template, template_reply


def home(request):
    steps = [
        {"title": "Paste an email", "text": "Who wrote it and what it says."},
        {"title": "Write your points", "text": "One short answer on each line."},
        {"title": "Copy the reply", "text": "Read it, change it and copy it."},
    ]
    return render(request, "mailhelper/home.html", {"steps": steps})


def about(request):
    return render(request, "mailhelper/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("email_template_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "mailhelper/form.html", context)


def email_template_list(request):
    context = {"templates": EmailTemplate.objects.visible_to(request.user)}
    return render(request, "mailhelper/email_template_list.html", context)


def email_template_detail(request, pk):
    template = get_object_or_404(EmailTemplate.objects.visible_to(request.user), pk=pk)
    context = {"template": template}
    return render(request, "mailhelper/email_template_detail.html", context)


@login_required
def email_template_create(request):
    form = TemplateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        template = form.save(commit=False)
        template.owner = request.user
        template.save()
        messages.success(request, "Email template added.")
        return redirect("email_template_detail", pk=template.pk)
    context = {"form": form, "heading": "Add an email template"}
    return render(request, "mailhelper/form.html", context)


@login_required
def email_template_update(request, pk):
    template = get_object_or_404(EmailTemplate, pk=pk, owner=request.user)
    form = TemplateForm(request.POST or None, instance=template)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Email template updated.")
        return redirect("email_template_detail", pk=template.pk)
    context = {"form": form, "heading": "Edit email template"}
    return render(request, "mailhelper/form.html", context)


@login_required
def email_template_delete(request, pk):
    template = get_object_or_404(EmailTemplate, pk=pk, owner=request.user)
    if request.method == "POST":
        template.delete()
        messages.success(request, "Email template deleted.")
        return redirect("email_template_list")
    return render(request, "mailhelper/confirm_delete.html", {"object": template})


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
        subject, demo_text = template_reply(email, body, my_name)
        text, source = write_with_ai(email, my_name, demo_text)
        context["result"] = {
            "email": email, "get_intent_display": dict(INTENTS)[guess["intent"]],
            "words": guess["words"], "template_name": template.name if template else "Basic text",
            "subject": subject, "text": text, "source": source,
        }
    return render(request, "mailhelper/write_reply.html", context)
