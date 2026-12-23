from common import *

code, LESSON = part8(
    fields='["title", "text"]', widgets='widgets = {"text": forms.Textarea(attrs={"rows": 8})}',
    shows="Title and Your text", empty_name="title")
