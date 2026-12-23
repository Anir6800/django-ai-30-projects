from common import *

code, LESSON = part8(
    fields='["name", "intent", "body"]', widgets='widgets = {"body": forms.Textarea(attrs={"rows": 8})}',
    shows="Name, For this kind of email, and Main text", empty_name="name")
