from common import *


def code(o):
    api(o, ["id", "note", "category", "amount", "date"],
        ["id", "month", "data", "tips", "source", "created_at"],
        ["data", "tips", "source"],
        "from expenses.services.reports import run_report", "run_report(self.request.user, **serializer.validated_data)", "expenses", "reports",
        init=False, r_extra='''
    def validate_month(self, value):
        user = self.context["request"].user
        if not user.expenses.filter(date__year=value.year, date__month=value.month).exists():
            raise serializers.ValidationError("You have no expenses in this month.")
        return value.replace(day=1)
''')


LESSON = lesson18("expenses", "reports", "run_report", "a month such as `2026-11-01`", "makes a monthly report",
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`You have no expenses in this month`", "Import the sample file first, or choose another month.")])
code, LESSON = part(code, LESSON)
