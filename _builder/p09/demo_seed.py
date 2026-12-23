from django.contrib.auth.models import User
from codehelper.models import Snippet
from codehelper.services.reports import run_report

user = User.objects.create_user("demo", password="demo-pass-123")
own = Snippet.objects.create(owner=user, title="My even number program", goal="Check if 10 is even",
    code="def is_even(number):\n    if number % 2 = 0:\n        return True\n    return False\n\n\nprint(is_even(10))\n")
run_report(user, own)
for snippet in Snippet.objects.filter(owner=None).order_by("pk"):
    run_report(user, snippet)
own.code = own.code.replace("% 2 = 0", "% 2 == 0"); own.save()
run_report(user, own)
