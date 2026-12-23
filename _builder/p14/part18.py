from common import *


def code(o):
    api(o, ["id", "title", "tone", "text", "created_at"],
        ["id", "draft", "tone", "original", "text", "changes", "source", "created_at"],
        ["tone", "original", "text", "changes", "source"],
        "from writer.services.rewriter import run_rewrite", "run_rewrite(self.request.user, **serializer.validated_data)", "drafts", "rewrites")


LESSON = lesson18("drafts", "rewrites", "run_rewrite", "a draft number", "rewrites a draft and saves the result")
code, LESSON = part(code, LESSON)
