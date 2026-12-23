from django.shortcuts import get_object_or_404, render

from .models import EmailTemplate


def home(request):
    steps = [
        {"title": "Paste an email", "text": "Who wrote it and what it says."},
        {"title": "Write your points", "text": "One short answer on each line."},
        {"title": "Copy the reply", "text": "Read it, change it and copy it."},
    ]
    return render(request, "mailhelper/home.html", {"steps": steps})


def about(request):
    return render(request, "mailhelper/about.html")


def email_template_list(request):
    context = {"templates": EmailTemplate.objects.all()}
    return render(request, "mailhelper/email_template_list.html", context)


def email_template_detail(request, pk):
    template = get_object_or_404(EmailTemplate, pk=pk)
    context = {"template": template}
    return render(request, "mailhelper/email_template_detail.html", context)
