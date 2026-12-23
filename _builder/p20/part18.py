from common import *


def code(o):
    api(o, ["id", "name", "intent", "body", "created_at"],
        ["id", "email", "subject", "text", "intent", "words", "template_name", "source", "created_at"],
        ["subject", "text", "intent", "words", "template_name", "source"],
        "from mailhelper.services.reply_writer import run_reply", "run_reply(self.request.user, **serializer.validated_data)", "templates", "replies",
        init=False, r_extra='''
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can choose only their own emails.
        self.fields["email"].queryset = self.context["request"].user.received_emails.all()
''')


LESSON = lesson18("templates", "replies", "run_reply", "an email number", "writes a reply for an email in the inbox",
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use the number of an email in your own inbox. You see it in the address of the email page.")])
code, LESSON = part(code, LESSON)
