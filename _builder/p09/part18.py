from common import *


def code(o):
    api(o, ["id", "title", "goal", "code", "created_at"],
        ["id", "snippet", "code", "score", "problems", "explanation", "source", "created_at"],
        ["code", "score", "problems", "explanation", "source"],
        "from codehelper.services.reports import run_report", "run_report(self.request.user, **serializer.validated_data)", "snippets", "reports")


LESSON = lesson18("snippets", "reports", "run_report", "a snippet number", "checks a snippet and saves the report")
code, LESSON = part(code, LESSON)
